# Implementation Verification Report — retain original-source closure through a direct target-IV replan

## Verification moment

- **Date:** 2026-08-09 03:54:17 +0200
- **Branch:** main
- **Commit:** `f0866819758b4d335aeb4583ec35069118983740` — `docs: record target IV origin closure implementation`
- **Impl guide:** `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253-impl-report-20260809-0336.md`
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01`
- **Source reports:** `docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md`
- **Reviewer:** Codex (impl-verify skill)
- **Toolkit version:** 7.2.0
- **Reasoning tier applied:** high — independent verification at the guide's required minimum. The implementation report records `high`, resolved for the implementing workstream to `gpt-5.6-sol` at `xhigh` with per-agent effort; this verification's active collaboration runtime did not expose a separately recordable model/effort selector.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 5 |
| DoD points met | 5 (100%) |
| Tests required | 3 categories |
| Tests existing | 3 / 3 (100%) |
| Tests passing | 3 / 3 categories; full Python and Node suites green |
| Branch coverage (changed files) | 65% overall branch-aware coverage for `references/review-cycle-phase-contract.py` in the full regression measurement |
| Mutation score (changed files) | N/A — no mutation-score runner is configured; failure-oriented relation mutations passed |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01` | verified | `c47724f588f00920eaaa3c27ee4523cd62c1ba05`; independent focused suites 242/242; full Python 728/728; Node 22 global gates green |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253-impl-report-20260809-0336.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253-verify-report-20260809-0354.md`
- Attempted set: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01`
- Re-measured set: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01`
- Cumulative verified set: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01`

---

## Per-card verification

### IMPL-01 — Bind an exact originating OP into the direct target-IV admission ✅

**Status:** Implemented as the narrow in-memory direct-origin form requested by the card; no generic ancestry, artifact discovery, or secondary state was introduced.

**DoD checklist:**

- [x] One current dirty verification head remains the singleton direct guide root, and every admitted repair card has exactly the `{current IV, origin OP}` sources — `references/review-cycle-phase-contract.py:1624-1684`.
- [x] Frozen provenance requires one matching current IV, one exact original card, and the card's one sole `docs/audits/` OP source; target membership, global openness, stale/foreign/cross-guide, and expanded shapes are refused before reset — `references/review-cycle-phase-contract.py:612-661`, `references/review-cycle-phase-contract.py:1566-1684`.
- [x] Valid admission atomically resets both target findings and target-open refs to the exact pair without consuming a round; the unchanged direct-only, carried, re-carried, pending-attempt, and round-bound paths all pass their regression tests — `references/review-cycle-phase-contract.py:1600-1623`, `references/review-cycle-phase-contract.py:1683-1684`; `tests/test_review_cycle_phase_contract.py:1868-2702`.
- [x] The `finding_guard` fixture proves that the exact verified two-source repair closes both identities, while partial, blocked, abstaining, and one-source foreign variants leave the appropriate ref open — `tests/test_finding_guard.py:1506-1658`.
- [x] Focused relation/mutation tests, phase-contract suite, finding-guard suite, full regression, quality gates, and holistic audit passed without lowering a gate or rewriting a committed lifecycle artifact.

**Tests:**

- Unit: ✅ exact valid chain, frozen input normalization, malformed-root/refusal, atomicity, pending-attempt, and target-state tests passed.
- Integration: ✅ `finding_guard` direct-IV fixture covers the verified exact pair and five non-closing variants.
- Mutation: ✅ `test_direct_origin_target_iv_guards_have_failure_oriented_mutations` validates construction, relation, global-open, singleton-root, exact-source, and reset checks; carried and re-carried mutation suites also passed.

**Edge cases:**

- ✅ Wrong/multiple dirty roots; stale/wrong IV; foreign/non-target or cross-guide original card; zero/multiple/foreign origin sources; omitted/extra repair-card sources; and dropped target state are refused without mutating the prior branch.
- ✅ The pre-existing direct-only, carried, re-carried, pending-admission, fifth-attempt, sixth-bound, and interface-gate behavior remains covered by the complete phase-contract suite.

**Architecture:** ✅ The frozen provenance value is isolated at the phase-contract boundary; `TargetIVReplanEvidence` copies validated mappings and the implementation retains only the direct verification head as a source root. The reference and `CLAUDE.md` document the same finite boundary.

**Notes:** The implementation added the documented lifecycle pattern to `CLAUDE.md` in addition to the guide's four scoped paths. That deviation is aligned with the repository's reusable-architecture convention and introduces no lifecycle state or artifact rewrite.

---

## Holistic audit

### Consistency across cards — ✅

There is one card and one finite mechanism. The phase-machine reference, executable contract, and `CLAUDE.md` describe the same one-head/two-ref boundary. Existing direct-only, carried, and re-carried branches remain explicit and passed their regression and mutation tests.

### Regressions — ✅

- `python3 -m unittest -v tests.test_review_cycle_phase_contract tests.test_finding_guard` — 242/242 passed.
- `python3 -m coverage run --branch -m unittest discover -s tests -t .` and an independent plain-suite confirmation — 728/728 passed.
- `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` — 93%.
- `python3 -m coverage report --include='tools/*' --fail-under=83` — 89%.
- `python3 references/finding_guard.py check --root . --base HEAD`, `python3 tools/skill_payload_budget.py`, `python3 -m ruff format --check .`, `python3 -m ruff check .`, `python3 -m mypy`, and shellcheck — passed. The final guard pass parsed this untracked report and reported 511 findings, 280 cards, and 202 open refs.
- Node v22.23.2: `npm ci`, read-only `npm audit --json` (escalated after sandbox DNS refusal), `npm run test` — 302 total / 298 passed / 0 failed / 4 skipped; `npm run test:coverage` passed with receipt `sha256:4ca9830122a0418dbe13cf67d171d3cf1ffe9435ad608c374c95075971257298`; `npm run format:check` and `npm run lint` passed. The unprivileged Node run could not launch local Chromium; the required local escalated rerun passed, so this is not a product regression.

### Missed aspects — ✅

The sole source finding, `OP-01`, required exact direct-origin provenance and Markdown closure. Both admission and closure behavior are independently covered; no omitted source-report requirement or new target-IV finding was found.

### Implementation cleanliness — ✅

The implementation diff is limited to the lifecycle mechanism, phase-machine reference, focused tests, and reusable architecture documentation. `git diff --check` is clean; no debug code, unexplained TODO, persisted registry, or rewritten committed artifact was found.

### Quality metrics — ✅

`references/review-cycle-phase-contract.py` measures 65% overall branch-aware coverage in the full Python run. The repository has no configured mutation-score runner, so no score is claimed; the dedicated failure-oriented mutation tests supply the available semantic check.

### Security & performance of new code — ✅

Exact path/ref validation, frozen provenance, immutable copied mappings, and strict two-ref equality prevent caller-supplied extra lineage. The code performs no artifact lookup, I/O, persistent-state write, or unbounded traversal on this route.

## Findings (sorted by severity)

No new target `IV-nn` findings.

## Recommendation

✅ **Conformance complete; outcome measurement pending** — the only card is independently verified,
no target IV is open from this verification, and all global checks are green. The source OP remains
in the phase machine's `outcome_pending` queue until its observable is measured independently.

## Next step

This report was initially untracked while the independent verifier wrote it, then staged for the
tracked-report content gate. Its `verified` row closes
`docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md#OP-01` in the current
`finding_guard.py open` derivation; commit preserves that conformance closure. No outcome
measurement was run here.

## Handoff

- Source: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md`, `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253-impl-report-20260809-0336.md`, none
- Scope: `docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253.md#IMPL-01`
- State: verified
- Evidence: `c47724f588f00920eaaa3c27ee4523cd62c1ba05`; `python3 -m unittest -v tests.test_review_cycle_phase_contract tests.test_finding_guard`
- Next: `/outcome-review docs/audits/operator-findings-20260809-0249-target-iv-origin-closure.md docs/impl-guides/operator-findings-20260809-0249-target-iv-origin-closure-impl-guide-20260809-0253-verify-report-20260809-0354.md`
