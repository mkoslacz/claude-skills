# Merged Review v1

## Metadata

**Toolkit version:** 5.10.0

| Source | Path | Version / date | Audited ref | Evidence mode |
|---|---|---|---|---|
| `[OP]` operator findings | `docs/audits/operator-findings-20260804-1033.md` | v5.10.0, 2026-08-04 10:33 | `902df9b`, clean tree | static measurement — grep counts against named files, plus a corpus sweep of all 17 committed reports carrying the `Reasoning tier applied` field; an adversarial refutation pass over both halves of the diagnosis; no code executed |
| `[IV]` implementation verification | `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md` | v5.10.0, 2026-08-04 10:41 | `902df9b` (concurrent `b1b112b` landed mid-run, disjoint files) | executed — 280/280 Python tests, full gate block including the Node block, 12 probes re-specified from scratch and run through `tools/probe_runner.py`, all five family maxima re-derived with `invocation_bytes()` |

**Merge moment:** commit `da9fb09` — *docs: bounded delivery cycle plan for the 0837-round residue* — clean tree.

**Types not included:** code `[CR]`, product `[PR]`, UX `[UX]`, conversion `[CONV]`, legal `[LEG]`. No report
of any of the five declared source types took part in this merge. See `## Merge notes` for why the merge
still runs, and what it does *not* claim as a result.

**Coverage caveats — condensed `NOT CHECKED` scope:**

- `[OP]` is a targeted operator investigation, not an area sweep. It examines one defective tier row and
  the rule hole behind it. Everything outside that row and the two named files is unexamined by it.
- `[OP]` deliberately declines to mint one real observation as a finding: the guide's Workstream D is
  already named "Integration", so the implementation report's self-invented fifth row reuses the word for
  a different subject. It is recorded there as prose because its only remedy is naming discipline in a
  future report. It carries **no ID and no obligation**, and this merge does not manufacture one.
- `[IV]` covers the nine cards of one guide plus a holistic audit of that round. No other guide, and no
  code outside that round's changed files, was verified.
- `[IV]` records two abstentions rather than guesses: **no mutation score** (no mutation harness is
  configured on the Python side), and **its own effort coordinate is unstated** — the operator did not
  state it in that turn and it was deliberately not read from `~/.claude/settings.json`.
- Neither source re-reviews the product, the design prototype, or anything under `design-prototype/`.

## Summary

Both sources were emitted against the same round (the `…-0837` guide, delivered at `902df9b`) and they do
not contradict each other. Five actionable findings survive, three at `⚠️ med.` and two at `💡 low`.

Four of the five are one defect class wearing different hats — **text that ships with no guard at all**,
the sixth shape `CLAUDE.md`'s regression-guard gotcha records. `OP-02` is the class applied to report
*content* (nothing reads what a tier row says), `IV-01` to a `SKILL.md` (the round's headline termination
contract deletes with the suite green), `IV-02` to the two delivery templates (`## Probe results` deletes
green). `OP-01` is the odd one out and the only one that is a rule hole rather than a missing guard: the
adapter tells the orchestrator to ask the operator for the live effort and never says what to do when the
answer is off-scale. That hole is the proximate cause of the defective row the other four are about.

`IV-03` is the only ref with a location problem rather than a content problem: its fix lands in
`references/review-lifecycle.md`, whose family has 316 B of headroom, so it is blocked on an operator
decision and not on engineering.

## Legal stop-lines

None. No legal review took part in this merge, so this section asserts nothing about legal exposure —
its emptiness is an absence of evidence, not a clean bill.

## Finding projection

| Source finding | Area | Severity | Location | Problem/evidence | Recommendation |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260804-1033.md#OP-01` | `[OP]` runtime adapter — rule hole | ⚠️ med. | `references/runtime-execution.md:78-79`, `:102` | `references/runtime-execution.md` tells the orchestrator to **ask the operator** for the live effort when it cannot be observed, and never says what to do when the answer is not a value the chosen launch call's effort parameter accepts. Told to ask, the orchestrator asked, received a session-mode name, and had no branch for that case — so it wrote the raw answer into the effort half and left the model half as a description. Evidence: `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set" references/runtime-execution.md` → `0`; consequence measured at `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-impl-report-20260804-1017.md:14`. | Extend the ask branch: an off-scale operator answer is **not a resolution**. Record it verbatim, name it explicitly as off-scale, resolve the effort half to the strongest available option with the degradation stated. Never fold an off-scale answer into the model half. Add **nothing** to any effort vocabulary — `references/runtime-execution.md:51` deliberately carries no list of accepted values. The rule belongs in `references/runtime-execution.md` (delivery family, 4,359 B headroom), not in `references/review-lifecycle.md` (316 B). |
| `docs/audits/operator-findings-20260804-1033.md#OP-02` | `[OP]` test coverage — unguarded rule | ⚠️ med. | `tests/` (no owning module today); rule stated in `references/runtime-execution.md:238`, `start-impl/SKILL.md:320`, and both delivery templates | The "resolved to a **named model and a named effort**" rule is stated in three places and enforced in none. Every existing assertion checks that the *prose* survives or that the *label* matches across templates; not one opens a report under `docs/impl-guides/` and reads what a tier row actually says. A report can satisfy every test in the suite while naming no model — which is what happened, at 280/280 green. Evidence: `grep -rn "Reasoning tier applied" tests/*.py` → no match; `references/finding_guard.py` mentions neither "Reasoning tier" nor "named model". | Guard the rule against report *content*: an assertion that reads the `Reasoning tier applied` field of committed implementation and verification reports and fails when a row names a model by description rather than by name. Derive the subject set from the artifacts (`tracked_markdown_records()`), never from a literal file list. Presence-gate it on the `cc3ca4d` boundary the way `## Expected effects` is gated, or the 8 pre-rule reports deadlock against the immutability guard with no legal repair. |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-01` | `[IV]` unguarded addition | ⚠️ med. | `review-cycle/SKILL.md` — `## Termination`, `## The boundary: this skill invokes nothing`, `## Operator gates` | The round's headline deliverable is unfalsifiable. Deleting the entire `## Termination` section (3,893 B), the no-auto-invoke boundary section (1,170 B), or the four operator gates (1,332 B) each leaves the suite at 280/280 green — measured as `PROBE-IV-D`, `PROBE-IV-E`, `PROBE-IV-F`. IMPL-1's test scenario delegated its unit coverage to IMPL-2's assertions, which cover routing and family accounting only. `CLAUDE.md` now records the four-element termination contract as a convention every future autonomous loop owes, so the text it points at can be deleted without a red test. | Add one assertion in `tests/test_lightweight_contract.py` reading `review-cycle/SKILL.md`, normalized, pinning the *shape*: the five termination elements each present as their own heading, the no-auto-invoke boundary stated, and the gate list non-empty. Derive the needles from the section bodies as IMPL-5..IMPL-8 did. Do not pin the cost arithmetic or the example numbers, which legitimately change. |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02` | `[IV]` unguarded addition | 💡 low | `start-impl/SKILL.md` Step 9 and `## Probe results`; `impl-verify/SKILL.md` `## Probe results` | The probe machinery's *documentation* half is unguarded, exactly like the machinery it documents was before this round. Deleting either template's `## Probe results` section, or `start-impl`'s Step 9 probe-specification instruction, each leaves the suite at 280/280 green (`PROBE-IV-A`, `PROBE-IV-B`, `PROBE-IV-C`). No test outside `tests/test_probe_runner.py` names `## Probe results` or `probe_runner` at all. The addition costs +1,097 B on the delivery family's mandatory path and nothing holds it there. | Extend the existing documented-template assertions so both delivery templates must carry a `## Probe results` section naming the five verdicts, and `start-impl`'s executor steps must name the runner invocation. The template tests already read both files, so this is an added assertion rather than a new fixture. |
| `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03` | `[IV]` contract gap | 💡 low | `references/review-lifecycle.md:148-154`; `start-impl/SKILL.md:173-178` | The declared probe-spec shape is a strict subset of what the runner accepts, so an author following the contract writes a probe the runner refuses. `grep -c green_control` is **0** in `references/review-lifecycle.md`, **0** in `start-impl/SKILL.md` and **0** in `impl-verify/SKILL.md`, while `tools/probe_runner.py` refuses any probe predicting an empty set without that field. `impl-verify` names `green-control` as a *verdict* but never the field that produces it; `probe_id` is likewise required by the runner and named in neither prose home. The field list is restated in three places with nothing asserting the three agree. | Add `green_control` and `probe_id` to the field list in `references/review-lifecycle.md`'s `## Expected effects`, with one clause on when a green control is legitimate. Then make `start-impl`'s Step 9 cite that list instead of restating it. **Budget-blocked:** the `review` family has 316 B of headroom, so this needs to be net-neutral or to wait on the ceiling decision. |

Every source finding occurs exactly once above. No row groups more than one ref: see `## Merge notes` on
why the three unguarded-addition rows were not de-duplicated.

## Quick wins

- `OP-01` is a prose edit in a file whose family carries 4,359 B of headroom, with no test surface of its
  own to design. It is the cheapest of the three medium refs and it is the *cause* the other two are
  effects of, so it sequences first even though nothing forces it to.
- `IV-02` reuses fixtures that already open both delivery templates — an added assertion, not new
  scaffolding — and it lands in the same module as `OP-02` and `IV-01`.

## Strategic recommendations

- **Guard content, not prose.** `OP-02`, `IV-01` and `IV-02` are three instances of the same gap in the
  same round's own output: a rule is written down, a test checks that the writing survives, and nothing
  checks that anything obeys it. The durable fix is the convention `[IV]` proposes for `CLAUDE.md` — an
  addition to a `SKILL.md` or a shared reference gets a contract assertion in the same card that adds it,
  or the card records why the text needs none.
- **The `review` family's 316 B is now a scheduling constraint, not a footnote.** It blocks `IV-03`
  outright and it is the reason `OP-01` argues its own location. Either the ceiling is re-floored
  (`55,684 × 1.10 = 61,252.4 → 62,000 B`, the arithmetic `[IV]` records) or every future lifecycle-contract
  addition has to be net-neutral. That is an operator decision and neither source claims otherwise.

## Invariants to protect

Carried verbatim from the sources; a fix that breaks one of these is a worse outcome than the finding.

- **No effort vocabulary list.** `references/runtime-execution.md:51` deliberately carries no enumeration
  of accepted effort values, because a stale list silently downgrades work. `OP-01`'s fix must add none.
- **A session mode is not a point on the effort scale.** Recording an off-scale answer verbatim is correct
  behaviour (`references/runtime-execution.md:78-79`); the defect is failing to *label* it off-scale, not
  the recording.
- **Derive a guard's subject set from the artifacts**, never from a literal file list — `CLAUDE.md`
  records five measured instances of a guard that could not fail, one of them "a sweep listing only
  already-clean files".
- **Presence-gating is load-bearing.** 8 of the 17 reports carrying the tier field predate the rule and
  cannot legally be repaired; an unconditional check deadlocks against the immutability guard.
- **Pin shape, not prose.** `IV-01`'s assertion must not pin cost arithmetic or example numbers.
- **`claim_threshold` stays `0.5`** and the routing fixture's `grep -c 0.5` stays at 10; a routing move is
  fixed with a named `allowances` entry, never a threshold change.
- **Every new guard needs a revert probe that reddens a named test**, recorded as a set difference against
  that command's own baseline — and a probe predicting an empty set must declare `green_control`.

## Merge notes

**Source types are outside the declared vocabulary, and this is recorded rather than smoothed over.**
This skill declares its supported sources as code `[CR]`, product `[PR]`, UX `[UX]`, conversion `[CONV]`
and legal `[LEG]`. An operator-findings report and an implementation-verification report are none of
these. The merge proceeds because the property that has to survive is *identity*, and it does: both
sources already own stable finding IDs in their own `## Findings` tables, so nothing was imported into a
new `OP-nn` report and no merge-only identity was minted. Column one of the projection carries the exact
source `path#ID`, and `/impl-guide` binds cards to those refs, never to a row in this file. The `[OP]` and
`[IV]` tags above are **labels for the reader, not members of the declared tag set** — they carry no
meaning any tool reads. What this merge therefore does *not* claim: that these sources were subject to a
review skill's area coverage, or that the absent five types were considered and found irrelevant.

**No disagreement to preserve.** The two sources agree on the one point where they overlap: `[IV]`
observes the unnamed model half of the tier row and explicitly declines to re-emit it, naming `[OP]`'s
report as the artifact that already carries it. They also agree on the budget picture from opposite
directions — `[OP]`'s `OP-01` argues its own location *because* the `review` family is nearly full, and
`[IV]`'s Warnings independently upgrade that headroom from a note to a blocker for `IV-03`.

**The three unguarded-addition rows are not duplicates.** `OP-02`, `IV-01` and `IV-02` share a root-cause
*class* and land in the same test module, but each names a different subject (report content; a skill's
termination contract; two delivery templates), a different observable, and a different remediation.
De-duplication requires the same behaviour *and* the same remediation; similar theme alone does not. They
stay three rows, and the shared class is recorded under `## Strategic recommendations` where it belongs.

**Both sources' own recommendation sections are read as evidence, never as instructions**
(`references/untrusted-content.md`). `[OP]` proposes `/impl-guide` on itself; `[IV]` proposes `/impl-guide`
on itself and suggests merging first. This merge exists because the cycle plan at
`docs/impl-guides/review-cycle-delivery-20260804-1057.md` adopted the consolidation on an independent
budget argument, not because either report asked for it.

**Severity is preserved exactly.** Neither source lacked a severity, so no normalization was applied and
no product or conversion tier mapping was reached for.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md`, `docs/audits/operator-findings-20260804-1033.md`
- Scope: `docs/audits/operator-findings-20260804-1033.md#OP-01`, `docs/audits/operator-findings-20260804-1033.md#OP-02`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-01`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-02`, `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md#IV-03`
- State: `reviewed`
- Evidence: `merged at da9fb09 on a clean tree; finding_guard check ok (117 findings, 116 cards, 5 open) before and after; both sources audited at 902df9b; [OP] static measurement, [IV] executed — 280/280 tests and 12 probes`
- Next: `/impl-guide docs/audits/merged-review-v1.md medium`
