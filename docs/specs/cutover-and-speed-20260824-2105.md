# Specification — cutover and speed

**Toolkit version:** 10.0.0
**Target:** /Users/botmateusz/workspaces/claude/claude-skills (branch `main`)
**Input:** the operator's request to stop the toolkit's looping, cut its execution time and remove
its redundancy; FINALPROMPT.md (2026-08-24) and its two adversarial reviews (Claude 13-agent
workflow, Codex); the five open source reports and the inherited guide named under §Sources.
**Status:** accepted by the operator, 2026-08-24 (decisions D1–D9 confirmed; P1 accepted as item 6)
— not a lifecycle artifact; promotion writes the source report

## Asked for

1. **The V3 optimization work ends in defaults or deletions, not artifacts.** Acceptance: the
   candidate-literal census reads 0, the three shadow tools and their three test modules are absent,
   and the review/delivery mandatory-path maxima each fall by at least 15,000 B with no ceiling
   raised.
2. **The loop-failure mechanism is repaired by deletion where possible.** Acceptance: the
   `expected_ceiling` self-derivation is gone
   (`grep -c 'expected_ceiling = refloored' tests/test_skill_behaviour.py` → 0), the fixture's
   second failure branch is gone, raising a ceiling is an operator gate, and the post-cutover
   reference classification is pinned.
3. **The suite is measurably faster.** Acceptance: `tests.test_context_packet` spawns ≤ 1,000 git
   processes (from 2,950); the goal-loop resolver test runs < 60 s standalone quiet (recorded
   baselines: 71.38 s audit / 107.95 s spec — the discrepancy is noted, both are beaten); the
   published Python gate runs < 1,700 s quiet and green; the concurrent runner appears in all four
   byte-identical gate-block copies, gated on A-02.
4. **A correct block reaches the operator as an intelligible walkthrough.** Acceptance: every
   blocked ledger written after the promotion commit names `guide-me` by path and carries the
   question, why it cannot be answered here, and one row per option with its cost; the
   intelligibility rule exists in `guide-me/SKILL.md`.
5. **Cost receipts state numbers** (telemetry, honestly labeled — this is not loop protection).
   Acceptance: every post-boundary implementation/verification/outcome report carrying a
   `Cost vector` row states the prompt/context byte value; the assertion opens the report corpus.

6. **C-01 resolved as a scope split** (accepted P1): one clarifying sentence in
   `references/runtime-execution.md` — the tier-degradation clause governs implementation-wave
   mapping; the `BLOCKED` clause governs protected verdict admission. Acceptance: the sentence
   exists in the file, landed inside OP-02's wave at net-negative mandatory delta. Both adversarial
   reviews independently found the two clauses have distinguishable scopes.

## Proposed (not asked for)

- None remaining — the single proposal (P1) was accepted by the operator on 2026-08-24 and moved to
  `## Asked for` item 6.

## Open questions

- None blocking. Every decision this package needs is recorded under §Operator decisions; the
  operator strikes any row before acceptance rather than answering mid-run.

## Out of scope

- `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11` and `#OP-12`
  (gate tiering, lane declarations): stay **open and unplanned**. Revisit when a quiet post-cutover
  profile exists — their own text requires one, and the recorded measurement shows role-narrowing
  saved nothing (688 tests/518.5 s union vs 404/537.1 s subset, both contended).
- `docs/audits/outcome-review-operator-findings-20260819-1440-session-learnings-skills-20260821-1455.md#EFF-01`
  and the pre-2026-08-20 backlog (~90 refs): untouched by this package.
- Retroactive edits to committed reports and ledgers (immutable; the receipt and ledger rules are
  boundary-partitioned instead).
- CI repair (red for an unconfirmed Actions-billing reason; green local gates do not imply green CI).

## Findings to promote

One stable `OP-nn` per outcome; severities are this report's own. Promotion copies this table and
the `## Expected effects` below into the source report unchanged.

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ❌ critical | the cost gate that cannot fail on growth | **Delete the ceiling's self-derivation so a ceiling is an ordinary pinned constant and raising one is an operator gate.** The ratchet arithmetic lives in **three** sites of `tests/test_skill_behaviour.py`, not one: the live-gate derivation (`inflated`/`refloored`/`expected_ceiling`) with its two uses — the equality check and the successor-receipt check, both of which must be rewritten to compare against the fixture's pinned `ceiling_bytes` or the module dies with `NameError`; the B5-rationale **generator**, which `assert`s `trim_action == "none"` and `current > previous_ceiling` and templates the ratchet sentence for future receipts — its future-ratchet path is deleted; and the B5-rationale **validator**, whose ceiling-arithmetic demand stays only for the recorded pre-boundary receipts (immutable history) and never for a post-boundary one. Remove the "or record a new measured_max_bytes and ceiling here with the reason" branch from the fixture's `on_failure`. One failure branch remains: trim. Note: the current check forbids *lowering* a ceiling, so OP-02's ceiling reduction is legal only after this card — the wave order is a hard dependency. |
| OP-02 | ❌ critical | eight candidates, zero defaults | **Every V3 candidate mechanic ends as the executed default or is deleted with its harness — no third state.** The eight route literals: `candidate-role-aware-v3`, `candidate-grouped-v3`, `candidate-extended-review-route-v3`, `candidate-latest-review-route-v3`, `candidate-redo-review-route-v3` (enable: control deleted), `candidate-memoized-v3` (delete — measured parse CPU −5.3% against peak RSS +174%), `candidate-node-reuse-v3` (delete), `candidate-compact-transport-v3` (repair its double-counted verification arm, then enable or delete inside this card — the operator's one-round exception ends with this package). Delete `tools/optimization_shadow.py`, `tools/review_shadow_evidence.py`, `tools/node_gate_evidence.py` and their three test modules. Relocate `### V3 prospective B0 shadow contract` (21,451 B) off the mandatory path **as a file-content trim into a new conditionally-cited reference — never by reconditioning an existing citation**, lower the review/delivery ceilings and re-record the maxima in the same commit. Rename the non-route refusal reason `candidate-plan-invalid-before-allocation` (`tools/probe_runner.py`) so nothing that is not a route wears the prefix. The Node gate carry-forward retires with its harness; all Node gates rerun fully, consistent with the recorded verifier-runs-both-suites decision. |
| OP-03 | ⚠️ medium | measured mechanical speed | **Land the three proven speed wins plus the packet repair, on the post-cutover tree.** (a) Resolve git for test runs to the non-shim binary at the test entry point, extending the existing single-`git`-symlink technique in `references/scratch_workspace.py` (never the whole developer `bin` — the recorded `python3`-shadowing gotcha). (b) Memoize `_markdown_link_destinations` in `tests/test_goal_loop_contract.py` (the sole surviving memoization site; the other two named sites die with OP-02's deletions), every assertion byte-identical. (c) Collapse `_validate_repository_and_commit` in `tools/context_packet.py` from four git spawns to one `rev-parse` naming three revisions — this file only, `references/finding_guard.py` stays excluded (~1.5 s/run). (d) Run the published Python gate one-process-per-module concurrently in all four byte-identical copies, **gated on A-02**: all four coverage floors measured under the concurrent runner before the docs flip, and the flip moves `test_every_documented_gate_block_copy_is_identical` and `test_ci_runs_the_coverage_commands_the_docs_publish` in the same commit. |
| OP-04 | ❌ critical | a correct block that reaches nobody, in words only its author can parse | **A terminal `BLOCKED` ends the driven turn by producing the guide-me walkthrough in the reply — the exact question, why it cannot be answered here, one row per option with its cost — and copies it into the ledger naming `guide-me` by path.** In the same card, `guide-me/SKILL.md` gains the intelligibility rule beside its blank-cell sentence: every subject a block names is defined in the block, in the operator's vocabulary, or given as an exact path, ref or command the operator can open; a session-internal identifier is expanded to what it says. `review-cycle/SKILL.md` is at exactly 33,000/33,000 B, so its routing sentence is offset by an equal in-file trim in the same commit; `guide-me/SKILL.md` (8,091 B, far below its family maximum) absorbs the rule freely. Honest label: routing repairs the measured failure (omission — 0 of 7 ledgers, one-skill isolation); intelligibility is judged by the operator reading a real walkthrough, and no substring count proves it. |
| OP-05 | ⚠️ medium | receipts that point instead of stating | **A cost receipt states values; an unrun shadow is recorded as such.** One sentence in `references/review-lifecycle.md`: a local count is discharged by its number, never by naming the file that holds it. Every post-boundary implementation/verification/outcome report carrying a `Cost vector` row states the prompt/context byte maximum of the families its round changed, at base and head; enforced by an assertion **over the report corpus**, ancestry-gated at the promotion commit (the current assertion opens SKILL templates — the measured reason 15 of 15 receipt-bearing reports omit the value). One sentence in `references/runtime-execution.md` (net-zero or negative mandatory delta, measured with the budget one-liner): a declared-but-unrun shadow records `failed`. Label: telemetry. After OP-02 there are no candidates left to declare; this rule is dormant by design, not evidence of enforcement. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `#OP-01` | The self-derivation assignment in the live gate. | `grep -c 'expected_ceiling = refloored' tests/test_skill_behaviour.py` | `1` |
| `#OP-01` | The fixture's write-a-bigger-number failure branch. | `grep -c 'or record a new measured_max_bytes' tests/fixtures/skill-behaviour/context-budget.json` | `1` |
| `#OP-02` | Distinct `candidate-*` literals in `references/*.py` + `tools/*.py`. | the exact census command recorded in `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-04` | `9` |
| `#OP-02` | Named shadow files present (3 tools + 3 test modules). | `for f in tools/optimization_shadow.py tools/review_shadow_evidence.py tools/node_gate_evidence.py tests/test_optimization_shadow.py tests/test_review_shadow_evidence.py tests/test_node_gate_evidence.py; do test -e "$f" && echo "$f"; done \| wc -l` | `6` |
| `#OP-02` | Review/delivery mandatory maxima and ceilings. | the live derivation recorded in `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05` | `{'review': (139252, 154000), 'delivery': (149190, 165000)}` |
| `#OP-03` | Git processes spawned by `tests.test_context_packet`. | the counting recipe in `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md` (wrapper exec'ing `$(xcrun --find git)`, 2 B/call log) | `2950` |
| `#OP-03` | Gate-block copies carrying the concurrent runner. | `grep -l 'concurrent' CLAUDE.md AGENTS.md README.md .github/workflows/tests.yml \| wc -l` (refine the token to the exact invocation at implementation) | `0` |
| `#OP-04` | Intelligibility-rule keywords in `guide-me/SKILL.md`. | the exact command recorded in `docs/audits/operator-findings-20260824-1727-guide-me-self-containment.md#OP-01` | `0` |
| `#OP-04` | Post-boundary blocked ledgers naming `guide-me`. | the `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-04` command, restricted to ledgers whose adding commit descends from the promotion commit | vacuous at emission (`0 of 0` post-boundary) |
| `#OP-05` | Post-boundary `Cost vector` reports omitting the byte value. | the `docs/audits/operator-findings-20260824-1901-delivery-terminal-states.md#OP-02` command, restricted to reports whose adding commit descends from the promotion commit | vacuous at emission (`0 of 0` post-boundary) |

## Card requirements (the guide author copies these into cards)

- **Wave order is a dependency chain, not style:** OP-01 (derivation deletion) → OP-02 (cutover;
  ceiling lowering is illegal before OP-01) → OP-03 (speed, measured on the smaller tree; A-02
  becomes cheaper after the deletions) → OP-04/OP-05 plus the classification pins.
- **The OP-01 rewrite trap:** `expected_ceiling` is used by the equality check and by the
  successor-receipt check (`previous_ceiling_bytes`); both must compare against the pinned fixture
  value after the deletion, or the module dies with `NameError`. The B5-rationale generator and
  validator are the second and third ratchet sites (see the finding); pre-boundary receipt
  validation stays, the future-ratchet template goes.
- **The classification pin** (same card as OP-01, installed *after* OP-02's relocation): membership
  shape — `'runtime-execution.md' in mandatory_references(...)`-style assertions for the five
  skills where the file is mandatory (`impl-guide`, `impl-verify`, `outcome-review`,
  `redo-code-review`, `start-impl`), plus `review-lifecycle.md`. A file-content trim into a new
  conditional reference keeps the pin green; reconditioning an existing citation reddens it — that
  distinction is the pin's entire purpose (the recorded evasion of the source finding).
- **Three suites redden on OP-02's deletions beyond the named test modules** — plan cards for them:
  `tests/test_default_optimization_admission_fixtures.py` (hard import of the deleted tool),
  `tests/test_skill_behaviour.py` (`NODE_CANDIDATE_*` constants and SKILL-fragment requirements
  naming the tools verbatim in four Markdown files), `tests/test_runtime_execution_contract.py`
  (pins the shadow-contract fragment). `tests/role_d2_integration.py` and
  `tests/test_default_optimization_admission_fixtures.py`: deleted with the tools or rewritten
  against `lifecycle_gate_dispatch` alone — record which, per file.
- **Coverage:** measure `tools/*` immediately after the deletions (the three files are ~3,800 of
  ~7,956 coverage statements at 86/73/79%; the recorded post-deletion aggregate is exactly 83%
  against the 83% floor). If short, raise `tools/lifecycle_gate_dispatch.py` (77%, ~166 missed
  lines, 250 branches, 69 partial) — never lower the floor.
- **Additional `**Source:**` refs** (the recurrence convention; enumerate with
  `finding_guard.py open`): OP-01 ← `…20260824-1901…#OP-01`. OP-02 ←
  `…20260822-1643…#OP-01`–`#OP-08`, `…20260822-0954…#OP-01`, `…20260823-2348…#OP-04`, `#OP-05`.
  OP-03 ← `…20260823-2348…#OP-01`, `#OP-02`, `#OP-03`, `…20260824-1813…#OP-01`. OP-04 ←
  `…20260824-1901…#OP-04`, `…20260824-1727…#OP-01`. OP-05 ← `…20260824-1901…#OP-02`, `#OP-03`.
- **Byte discipline:** `tools/skill_payload_budget.py` stays green (33,000 inclusive);
  `review-cycle/SKILL.md` edits are offset in-file; re-derive the binding family with the CLAUDE.md
  one-liner before every mandatory-path edit. All four SKILL/reference fragment edits for the
  deleted tools are removals.

## Operator decisions (accepted by the operator, 2026-08-24)

| # | Decision |
|---|---|
| D1 | The five `OP-06`–`OP-10` rejections at `c727891` stand. No session re-asks. |
| D2 | `2348#OP-11`/`#OP-12` stay open and unplanned this engagement (see §Out of scope). |
| D3 | The inherited guide `…20260822-1703` lineage closes **via recurrence**: its nine refs are additional Sources on OP-02's cards; there is no Round A re-attempt; its blocked verification (`…verify-report-20260823-1442.md`) remains that lineage's recorded terminal. This row is the explicit operator authorization for the one new package. |
| D4 | Compact transport: accounting repaired, then enable-or-delete inside OP-02. The one-round exception ends with this package. |
| D5 | C-01 resolved as the scope split (accepted P1, now `## Asked for` item 6). |
| D6 | Node gate carry-forward retires with `node_gate_evidence.py`; all Node gates rerun fully. |
| D7 | Concurrency in all four gate-block copies and CI: accepted, gated on A-02 (floors measured under the concurrent runner first). |
| D8 | Git fan-out scope: `tools/context_packet.py` only. |
| D9 | **Receipt semantics in this runtime.** The code-owned `direct_launch_receipt` source for a fresh protected verifier is the harness launch record itself — the tool-use record / workflow journal entry of the launch call, carrying the explicit model and effort selectors, the fresh agent/run identifier, and the harness timestamp. The verification report copies those values verbatim into the required `json` fence; no value is authored as prose. A required key with **no** harness-provided value is recorded and blocked **by name** — the exact missing coordinate, never a whole-contract 0% block — and the turn ends with the operator walkthrough for that one key. This defines what the receipt *is* here; it removes no key and weakens no equality check of `direct-protected-admission-v1`. |

## Promotion

This specification is committed to the repository (an untracked file refuses the staged-gate plan —
`finding_guard.py` names it — so the acceptance commit is part of unblocking). Promote into exactly
one
`docs/audits/operator-findings-YYYYMMDD-HHMM-cutover-and-speed.md` (minute stamp of the promoting
session) carrying the findings, expected effects and a complete five-field Handoff with
`Next: /impl-guide {report} medium --runtime-profile promoted --goal`. Run
`python3 references/finding_guard.py check --root . --base HEAD`, commit, and treat the report as
immutable. This specification stays here as the record of how it was reached.
