# Implementation Report — IMPL-03 repair, the reference's rule pinned against the guard

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Source report:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`
- **Newest prior implementation evidence:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2001.md`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03`
- **Result commit:** `a72dbaf868a8d499075f85a05672c963869ff738`
- **Toolkit version:** 9.0.0
- **Runtime and workspace mode:** Claude Code, `Workflow` launch call, isolated Git worktree, orchestrator integrating by cherry-pick.
- **Reasoning tier applied:** `standard`/`default` → **Sonnet 5**, effort **`xhigh`**, per-agent. No degradation, uplift or escalation.
- **Agent bases:** the agent read the expected base `307ac0d` directly; no fast-forward needed.
- **Baseline tests:** Python 1019
- **Final tests:** Python **1024** (+5 across both round-2 repairs)
- **Branch coverage (changed files):** N/A — the repair is test-only; no floored module changed and all four floors pass.
- **Mutation score (changed files):** N/A; non-inertness measured by three revert probes.
- **Managed-probe capacity evidence:** `not applicable`.
- **Managed-probe owner closeout:** `not applicable`.
- **Source-integrity evidence:** measured at the result commit: `0` worktrees beyond the primary checkout (`git worktree list &#124; tail -n +2 &#124; wc -l`); `0` `impl-save` tags (`git tag -l 'impl-save/*' &#124; wc -l`); `0` `worktree-wf` branches (`git branch --list 'worktree-wf_*' &#124; wc -l`). `git status --porcelain` empty.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` → `ok (604 findings, 353 cards, 170 open)`.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | implemented | `a72dbaf`; both previously-unpinned thirds now pinned, each by a derived check rather than a hardcoded copy; three revert probes match |

Fix level: inline (1 occ.).

## What the repair changed, and what it deliberately did not

**Neither reference file was edited.** The verifier's gap was test coverage, not content, so
`references/committed-artifact-repair.md` and `references/review-lifecycle.md` carry a **zero-byte
delta** and the delivery byte cascade does not move. The repair is 147 lines in
`tests/test_lightweight_contract.py`.

**"The reference exists" is now pinned.** `test_every_reference_citation_inside_a_reference_resolves`
generalises the forward-existence sweep, which walked only `*/SKILL.md`, to every `references/*.md`
file's own citations. Measured: the live tree has zero violations, and moving the reference out
reddens exactly this test — reproducing the gap the verifier measured, where deleting the file left
the module green at 39/39.

**"Its named rule matches what the guard emits" is now pinned, on both sides derived.** The quotes are
extracted from the reference by regex and never retyped. The immutability message is compared against
a set of templates **AST-parsed out of `references/finding_guard.py`'s own f-strings** — every
`JoinedStr`'s constants kept, every interpolation collapsed to one sentinel. The Handoff-Scope
mismatch shape is checked by **calling `_validate_scope` for real** on a synthetic artifact built from
sentinel tokens and comparing the string it actually returns. A second hardcoded copy of the message
would have been the same defect one level down, which the card said in as many words.

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-R1a` | `…#IMPL-03` | `references/committed-artifact-repair.md` | the whole file moved out of the tree, its citation in `references/review-lifecycle.md` left untouched | `python3 -m unittest tests.test_lightweight_contract.LightweightContractTests.test_every_reference_citation_inside_a_reference_resolves` | match | `test_every_reference_citation_inside_a_reference_resolves` |
| `PROBE-R1b` | `…#IMPL-03` | `references/finding_guard.py` | `{path}: committed lifecycle artifact is immutable; write a new file` → `{path}: this artifact is frozen; open a ticket with the release manager` | `python3 -m unittest tests.test_lightweight_contract.LightweightContractTests.test_committed_artifact_repair_quotes_match_the_guard` | match | `test_committed_artifact_repair_quotes_match_the_guard` |
| `PROBE-R1c` | `…#IMPL-03` | `references/finding_guard.py` | `{path}: committed lifecycle artifact is immutable; write a new file` → `{path}: committed lifecycle artifact is immutable; open a ticket instead` | `python3 -m unittest tests.test_lightweight_contract.LightweightContractTests.test_committed_artifact_repair_quotes_match_the_guard` | match | `test_committed_artifact_repair_quotes_match_the_guard` |

`PROBE-R1c` is the one worth keeping. It preserves the word `immutable`, so it cannot be caught by the
block selector that finds the quote — only the AST-derived template equality catches it. Without that
variant, `PROBE-R1b` alone would have proven the selector works and left the actual comparison
unmeasured. Every restore was `diff`-verified byte-identical.

## Warnings

- **`_cells` does not honour the `\|` escape the contract promises.** `references/review-lifecycle.md`
  states that a literal `|` inside a probe-table cell is escaped as `\|` "so it does not split the
  row", but `finding_guard.py`'s `_cells` splits on a bare `|` with no unescape. Measured while
  writing this round's decision report: three rows carrying a shell pipe shifted their columns and
  the checker reported the delivery-commit cell as empty. Worked around here with `&#124;`, which
  renders as a pipe and does not split. **This is the same class the cycle exists to close — a rule
  in prose that no code honours — and it is not carded.**

## Deviations from plan

- The card's scope named only the two reference files. The repair needed a test file, and the absence
  of one in the original scope is precisely why the gap existed; `tests/test_lightweight_contract.py`
  was added to the repair's ownership deliberately.

## Failed / skipped cards

None.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2204.md`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- Scope: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03`
- State: `implemented`
- Evidence: `a72dbaf`; Python `Ran 1024 tests`, `OK`; guard ok (604 findings, 353 cards, 170 open); three revert probes, all `match`, including the variant that isolates the AST-template equality from the block selector
- Next: `/impl-verify docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2204.md`
