# Specification — admission launch precondition, blocked-form channel, runtime record map, Luna effort

**Toolkit version:** 11.0.0
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` at `e4eec84d3756325e7d8d564a4f330b32179f2359`
**Input:** operator decisions in conversation — "D1 B", "D2 B", "D3 A -> B+C przez operator brief",
and "te dwie nowe pozycje z weryfikacji"; plus the measured evidence in this session's investigation
workflow and `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md`
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## Asked for

1. **`economy`-tier Luna resolves at `max` on the Codex route** (operator: "D1 B").
   Acceptance: `references/runtime-execution.md`'s advisory calibration `economy` row, GPT column,
   no longer resolves Luna below `max`, and the `standard`-row assertion in
   `tests/test_runtime_execution_contract.py` still passes unchanged.

2. **Cross-harness delivery stays allowed, with head discipline recorded** (operator: "D2 B").
   Acceptance: a stated rule that no commit may land between the last writer's terminal event and
   the verifier's admission, because every `admitted_writer_rows[].final_head` must equal the
   verifier's admitted HEAD. Measured violation this session: `fa06a1f` moved HEAD past writer head
   `9e690fb` and cost an extra repair round.

3. **The launch precondition is stated where the operator reads it** (operator: "D3 A", first).
   `impl-verify/SKILL.md:37` says only "**Run this skill in a fresh session**".
   `references/runtime-execution.md:167-168` requires "Launch the fresh verifier with explicit model
   and effort selectors accepted by that launch call, and retain its launch receipt." A top-level
   fresh session satisfies the skill and fails the reference.
   Acceptance: the skill's fresh-session paragraph requires a *launched* sub-agent with explicit
   selectors, and `tools/skill_payload_budget.py` still exits 0.

4. **The pre-admission blocked form gains a channel naming the missing coordinate** (operator: "D3 B").
   Acceptance: a blocked report can name which admission coordinate was unavailable, and a guard
   requires it; the one already-committed blocked report does not deadlock the immutability guard.

5. **The runtime-neutral writer/verifier record map is documented** (operator: "D3 C").
   Acceptance: `references/runtime-execution.md` states, per runtime, where the launch receipt and
   the writer terminal record live, dated, with no vendor-model slug outside the advisory table.

7. **Item 3 ships with an offsetting trim** (operator: "to niech będzie trim").
   `impl-verify/SKILL.md` has 9 B of headroom, so the reworded paragraph is paid for by cutting prose
   that restates a rule owned by another file. No `TARGET_EXEMPTIONS` entry.
   Acceptance: `wc -c impl-verify/SKILL.md` ≤ 33,000 and `tools/skill_payload_budget.py` exits 0, with
   both byte deltas named in the implementation report.

6. **`IV-01` from the v15 verification is carried into the same delivery** (operator: "te dwie nowe
   pozycje z weryfikacji").
   Acceptance: the guard added for the gate block's Node-22 line makes deletion from all three copies
   redden a test.

## Proposed (not asked for)

1. ~~**P1 — name the trim that pays for item 3.**~~ **ACCEPTED 2026-08-26** (operator: "to niech będzie trim"). Now item 7 under `## Asked for`. `impl-verify/SKILL.md` is 32,991 B against
   `TARGET_BYTES = 33,000`: 9 B of headroom. Three candidate rewordings measure +88 B, +60 B and
   +44 B; all three breach, and `tools/skill_payload_budget.py:183` returns 1 on any over-target file
   without a reviewed exemption. Proposal: pay for it from `#### 2c. Tests` (2,450 B) or
   `## INVOCATION CONTRACT` (2,211 B), whose prose restates rules that also live in
   `references/review-lifecycle.md` and `references/runtime-execution.md`.
   **accept / drop / defer** — serves whoever implements item 3; costs one extra file to re-read and
   re-measure during implementation. Without it item 3 cannot ship at all.

2. **P2 — give item 4 a self-invalidating boundary.** Adding a permitted field means the one
   committed blocked report (`…-verify-report-20260826-0814.md`) will not carry it. Proposal: derive
   the guard's subject set against a boundary commit exactly as `NamedModelInReportsTests` does with
   `TIER_RULE_COMMIT`, rather than listing the report as an exception.
   **accept / drop / defer** — serves the immutability guard; costs the boundary-commit constant.
   Without it the guard deadlocks with no legal repair.

## Open questions

None. The one that was open — whether the `economy` tier survives on the Codex route — was answered
by the operator on 2026-08-26 and is recorded under `## Out of scope`.

## Out of scope

- **The `IMPL-3` repair from the v15 verification.** It is a `partial` card and
  `references/review-lifecycle.md`'s dirty-route boundary keeps it on its own guide:
  `/start-impl docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md IMPL-3
  docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md`.
  Creating a new guide for it is explicitly forbidden. It is named here so a later reader does not
  read its absence as an oversight.
- **`CR-01` (CI has never run the gates).** Operator-gated on a GitHub token scope; unchanged.
- **`CR-06`..`CR-10`** (low). Below the delivery floor; still open in the v15 report.
- **Removing the `economy` tier, on the Codex route or anywhere else.** Answered by the operator
  2026-08-26: the split survives, "bo w claude medium i low innymi się robi" — on the Claude route
  `economy` and `standard` resolve to genuinely different models (Haiku 4.5 or Sonnet 5 at `low`
  versus Sonnet 5 at `xhigh`), so the tier vocabulary carries real meaning independently of Codex.
  A correction to this document's own earlier reasoning: the tiers do **not** fully collapse on Codex
  either. Only their first move coincides. `references/runtime-execution.md:311-312` gives them
  different escalation ladders — `economy` advances to `standard/default` on failure, while
  `standard/default` advances to its promoted rung — and `:338` gives `standard` a promoted rung
  (Terra) that `economy` has never had.

- **Changing the `standard` row of the advisory calibration.** It already resolves Luna to its
  strongest accepted effort; the v15 round's `medium` was a conformance failure, not a contract one.
