# Implementation Verification Report — Local token-efficiency, first pass

## Semantic retrieval

- **Semantic summary:** Independent local verification found two remaining correctness gaps in the lossless-output implementation: a parent-directory symlink race in graph evidence publication and an undiscoverable default Node evidence location.
- **Delivery state:** implementation is integrated but not verified; both original capability cases remain open pending a focused remedial guide.
- **Provenance:** guide art_skill_token_efficiency_plan_r2_20260730; attempts attempt_skill_token_efficiency_graph_20260730 and attempt_skill_token_efficiency_quality_20260730; implementation report art_skill_token_efficiency_implementation_20260730.
- **Boundary:** this is local code and test verification only. It makes no deployment, release, network, or client-side tokenizer claim.

## Lineage

- **Project:** project_claude_skills / github.com/mkoslacz/claude-skills.
- **Guide:** art_skill_token_efficiency_plan_r2_20260730 at sha256:1b5ae69ab48c57fb8c0102ce6b2e5628cad86f46047b638bf6b80f9373c627ab; run run_skill_token_efficiency_plan_r2_20260730.
- **Implementation report read:** art_skill_token_efficiency_implementation_20260730 at sha256:3bd83a683c315c56c01f7390726e95ab19d170a03e4c1337ac5870e8d8b0bc94; run run_skill_token_efficiency_implementation_20260730.
- **Verification run / artifact:** run_skill_token_efficiency_verify_20260730 / art_skill_token_efficiency_verify_20260730.
- **Verified ref set:** repo_claude_skills / toolkit → sha256:b1a46cbc8719233e765b65266f30941b1aa2b19dd8181e7a8d72a3aa47b29d21.
- **Graph frontier before this verify:** evt_skill_token_efficiency_implementation_artifact_20260730.
- **Authority:** only impl-verify-record can resolve either covered case.

## Verification verdict

**Requires fixes — both cards are functionally close but fail stated safety or evidence-retrieval requirements.** The negative-path tests cover static unsafe targets and Node child failure, but independent code inspection identified two paths those tests do not close. No original case is marked resolved by this report.

## Verification moment

- **Date:** 2026-07-31 02:33 CEST.
- **Branch / commit:** codex/quality-terminal-implementation-20260730 / b439d3d8b4bd6e12c8427aa58bc57b14f3b90273.
- **Verification context:** this was an independently re-read and re-executed local check in the same interactive session as implementation, not a fresh model session; that boundary is explicit rather than treated as independent release evidence.
- **External evidence:** graph projection receipt /private/tmp/skill-token-verify-project-cases-20260730.json (sha256:6e5c4d01d48b5fb012b9e0956cd2197f8ec52830349742b7c5f7247e2532712e); Node transcript /private/tmp/skill-token-verify-node-ZU5W5E/transcript.log (sha256:287f63aa9bc43d6cb818efd44cfec938c3fef526a941420d3e5571964d9a0d9a, 11,542 bytes).

## Quality gates

| Gate | Result |
|---|---|
| Compact graph transport: independent focused Python set | 9 passed; default and external compact projection matched byte-for-byte (2,124 bytes, sha256:b5e0b05d167c4810156df132433b44e56aa9057c7366af9e28e306286ef8d4b6) |
| Graph compact target reuse / directory negative checks | refused with PROJECT_CASES_COMPACT_OUTPUT_ALREADY_EXISTS |
| Terminal router quality tests | 4 passed |
| Terminal router suite | 17 passed |
| Node executable-quality tests | 6 passed |
| Node coverage with explicit external evidence path | 56 tests; digest and independently re-hashed 11,542-byte transcript agree |
| Lineage preflight and lint | complete before verification writes |

## Per-card verification

### IMPL-1 — Retain complete graph facts without forcing them through stdout — persists

Default output compatibility, compact byte equality, bounded receipt, static unsafe-target rejection, and instruction links all pass. lineage/cli.py resolves the requested path during preflight, then re-traverses the parent path by name during mkdir, lstat, open, link, and cleanup. A concurrent replacement of that already-checked parent with a symlink into the checkout can therefore redirect the final projection or temporary file there. O_NOFOLLOW protects only the temporary file's final component. This violates the card's symlink-escaping and fail-closed requirement.

### IMPL-2 — Keep full local test evidence while bounding successful output — persists

The router is quiet on success, transcript persistence is byte-exact, explicit external evidence paths work, failure output is bounded and nonzero, and the ratchet remains enforced. On the default temporary-path route, however, run-node-coverage.js emits only digest and byte count. It neither prints nor returns the generated external path, while the card explicitly requires a bounded result containing the external path, byte count, and digest. The evidence is retained but cannot be located by a caller that relied on the safe default.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|---|---:|---|---|---|---|
| case_cf8cf55d3d77ed246cebb0fd | 1 | persists | unverified | open | Parent-directory symlink race at lineage/cli.py:1373-1464; the original no-follow promise does not cover parent components. |
| case_94350212ede69330afd000f7 | 1 | persists | unverified | open | Success receipt at design-prototype/tools/quality/run-node-coverage.js:192-195 omits the default evidence path required to retrieve retained bytes. |

## Holistic audit

### Consistency across cards — ⚠️

Both changes correctly avoid forwarding large success output, but each needs a small recovery to make its lossless evidence claim operational under its stated boundary.

### Regressions — ✅

Focused Python and Node suites passed, and the full Node coverage command retained a byte-exact external transcript. No package command, coverage floor, or network behaviour changed in the checked surface.

### Security & performance of new code — ❌

The graph writer race permits a caller-controlled concurrent filesystem change to break the outside-checkout guarantee. The Node issue is not a data-loss path, but it makes default evidence unreachable and therefore fails the required evidence transport contract.

## Findings

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| 1 | DoD gap | high | IMPL-1 | lineage/cli.py:1373-1464 | Compact publication validates a resolved path but re-traverses parent names, so a concurrent parent-directory symlink swap can write inside the checkout despite the outside-root guarantee. | Anchor traversal, creation, link, cleanup, and fsync to no-follow directory descriptors; add parent-symlink and deterministic swap-race tests. |
| 2 | DoD gap | medium | IMPL-2 | design-prototype/tools/quality/run-node-coverage.js:192-195 | A successful default evidence run retains the transcript but does not expose its generated external path, so callers cannot retrieve the promised full evidence. | Include the safe external evidence path in the bounded success receipt and cover both explicit and default-path retrieval. |

## Continuation facts

- **Exact verification receipt:** art_skill_token_efficiency_verify_20260730 / run_skill_token_efficiency_verify_20260730 at the verified ref set above; both source cases were inspected and remain open.
- **Finding state:** fixes required; the two rows must be admitted as related remediation cases and planned before another implementation attempt.
- **Boundary:** no deployment or release state was observed or inferred.
