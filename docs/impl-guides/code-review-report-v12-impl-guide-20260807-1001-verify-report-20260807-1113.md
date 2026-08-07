# Implementation Verification Report — v12 critical convergence

## Verification moment

- **Date:** 2026-08-07 11:13:05 CEST
- **Branch:** `main`
- **Commit:** `e1e4e04f0e2d88bfc5fc2e24b1b8a01d4c0ec1c7` — `docs: record v12 critical implementation [IMPL-1-IMPL-3]`
- **Impl guide:** `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001-impl-report-20260807-1037.md`
- **Source reports:** `docs/audits/code-review-report-v12.md`
- **Reviewer:** Codex (fresh independent `impl-verify` session)
- **Toolkit version:** 7.1.0
- **Reasoning tier applied:** `high` — fresh Codex verifier on `gpt-5.6-sol` at `xhigh`; implementing tiers read from the implementation report: IMPL-1 and IMPL-3 `high` → `gpt-5.6-sol` at `xhigh`, IMPL-2 `standard` → `gpt-5.6-sol` at `high`

## Dashboard

| Metric | Value |
|---|---|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 15 |
| DoD points met | 15 (100%) |
| Tests required | 6 card-level checks (3 focused contract suites, 3 revert probes) |
| Tests existing | 6 / 6 (100%) |
| Tests passing | 6 / 6 |
| Branch coverage (changed runtime files) | `references/finding_guard.py` 93%; `refresh.js` 96.84%; Node ratchet passed |
| Mutation score (changed files) | N/A — no mutation runner; 3 / 3 byte-exact revert probes matched |
| New findings (holistic audit) | 0 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-1` | verified | `e1e4e04`; independent identity-path exercise, focused Python suite, sub-root contracts, and `PROBE-IMPL-1` |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-2` | verified | `e1e4e04`; focused Node execution/plan suites, full Node suite, and `PROBE-IMPL-2` |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-3` | verified | `e1e4e04`; live-step parser exercise, ten real template materialisations, focused Python suite, and `PROBE-IMPL-3` |

---

## Probe results

Each probe used a different fresh `git clone --local` at `e1e4e04f0e2d88bfc5fc2e24b1b8a01d4c0ec1c7`. The Python probes used the validating runner. The Node probe used baseline → byte-exact mutation → same command → set difference → snapshot restore → `cmp`, because `probe_runner.py` intentionally validates only unittest output.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `PROBE-IMPL-1` | `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-1` | `references/finding_guard.py:315` | `PROBE-IMPL-1 exact payload below` | `python3 tools/probe_runner.py --spec probe.json --root .` (`python3 -m unittest tests.test_finding_guard`) | match | `test_a_naming_cell_holds_the_card_and_nothing_else`, `test_a_struck_decision_ref_closes_nothing_but_a_visible_ref_beside_it_does`, `test_an_inline_hidden_decision_closes_nothing_but_a_visible_ref_beside_it_does`, `test_an_inline_hidden_verification_closes_nothing_but_a_visible_ref_beside_it_does`, `test_reader_visible_masking_preserves_every_source_line`, `test_tilde_fence_literals_do_not_mask_a_card_between_them` |
| `PROBE-IMPL-2` | `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-2` | `design-prototype/tools/refresh.js:331` | `PROBE-IMPL-2 exact payload below` | `node --test test/refresh/refresh-manifest-execution.test.js` | match | `a contained prototype.json script cannot run without the operator opt-in` |
| `PROBE-IMPL-3` | `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-3` | `tests/test_lightweight_contract.py:178` | `PROBE-IMPL-3 exact payload below` | `python3 tools/probe_runner.py --spec probe.json --root .` (`python3 -m unittest tests.test_lightweight_contract.LightweightContractTests.test_ci_runs_the_lossless_guard`) | match | `test_ci_runs_the_lossless_guard` |

### PROBE-IMPL-1 exact payload

**Old:**

```text
    for pattern in (HTML_COMMENT, STRIKETHROUGH):
```

**New:**

```text
    for pattern in ():
```

### PROBE-IMPL-2 exact payload

**Old:**

```text
    timeoutMs: positiveTimeout(previews.timeoutMs, 'prototype.json refresh.previews.timeoutMs'),
    requiresOptIn: true,
    script: declared[1],
```

**New:**

```text
    timeoutMs: positiveTimeout(previews.timeoutMs, 'prototype.json refresh.previews.timeoutMs'),
    script: declared[1],
```

### PROBE-IMPL-3 exact payload

**Old:**

```python
    assignments: list[str] = []
    output_tokens = ["echo", "base=$base", ">>", "$GITHUB_OUTPUT"]
    for line_number, line in enumerate(step.splitlines(), start=1):
        if line.lstrip().startswith("base="):
            assignments.append(_direct_base_rhs(line, line_number))
            continue
        if "base=" not in line:
            continue
        try:
            tokens = _shell_tokens(line)
        except ValueError as error:
            raise ValueError(
                f"line {line_number}: unparseable shell containing base=: {error}"
            ) from error
        if tokens == output_tokens:
            continue
        if any("base=" in token for token in tokens):
            raise ValueError(
                f"line {line_number}: unsupported shell form containing base="
            )
    return assignments
```

**New:**

```python
    return re.findall(r'^\s*base="([^"]*)"\s*$', step, re.MULTILINE)
```

---

## Per-card verification

### IMPL-1 — One reader-visible identity boundary for lifecycle artifacts ✅

**Status:** Verified exactly as planned; CommonMark remains the block authority and one line-preserving reader-visible projection feeds every identity-producing parser.

**DoD checklist:**

- [x] No reader-invisible comment or exact-two-tilde strikethrough creates or closes lifecycle identity — `references/finding_guard.py:285-351` and `:888-930`; an independent materialised document checked findings, cards, results, verifications, projections, decisions, effects, Handoff Scope, and naming-cell residue.
- [x] A CommonMark multi-token fence contributes no live lifecycle row — `test_a_multi_token_info_string_opens_a_fence` and `test_a_card_verification_in_a_multi_token_fence_closes_nothing` passed.
- [x] `check --root <subdirectory> --base HEAD` reaches the same artifacts and rejects the same missing-Handoff and unlicensed-downgrade cases — `test_a_clean_subdirectory_root_passes_and_reaches_every_artifact`, `test_a_subdirectory_root_reports_the_same_downgrade_error`, and `test_a_subdirectory_root_still_demands_a_complete_handoff` passed.
- [x] Existing parser/Git boundary tests remain green and no local fence recogniser exists — `_read_markdown` still uses the CommonMark pipeline; the module has no `FENCE` recogniser.
- [x] The byte-exact revert probe matched exactly the six predicted contract tests and restored the target byte-for-byte.

**Tests:** Focused Python contract run passed; the full Python regression suite passed. True `~~~` literals remained visible while real `~~...~~` spans were masked, and multi-line masks preserved every source-line position.

**Architecture:** ✅ Inline visibility is projected after CommonMark block parsing and before all identity parsers; `_naming_mentions` reuses the same projection. Git prefix normalisation, `--no-relative`, and the sub-root reach floor remain intact.

### IMPL-2 — Require explicit execution opt-in for every prototype-owned preview command ✅

**Status:** Verified; both manifest and package plans carry `requiresOptIn`, and both reach one invocation-level gate before execution.

**DoD checklist:**

- [x] A `prototype.json` preview command cannot execute without per-run opt-in — the real subprocess test leaves the marker absent and reports the manifest source plus both authorization routes.
- [x] Manifest and packaged project-script routes share the same plan invariant and execution gate — `design-prototype/tools/refresh.js:240-263`, `:327-335`, and `:382-398`.
- [x] A contained manifest command runs with either `--allow-package-scripts` or `REFRESH_ALLOW_PACKAGE_SCRIPTS=1`; both integration paths passed.
- [x] Focused Node suites and the full Node suite passed; the Node coverage ratchet passed.
- [x] The byte-exact revert probe reddened only `a contained prototype.json script cannot run without the operator opt-in`, then `cmp` confirmed restoration.

**Edge cases:** No declaration remains an ordinary skip. Malformed declarations, outside-root paths, foreign interpreters, Node options in the script slot, and invalid timeouts refuse while building the plan, before the opt-in gate or spawn site. The plan retains the pinned `process.execPath`, contained script path, bounded timeout, and one execution site.

**Architecture:** ✅ Authorization stays on the plan consumed by the single execution site; containment narrows execution but does not replace consent.

### IMPL-3 — Make the CI base guard reject every unapproved assignment spelling ✅

**Status:** Verified; the bounded parser sees all effective `base=` forms in the named workflow step or fails closed without evaluating shell text.

**DoD checklist:**

- [x] Every effective assignment is extracted or refused — independent cases covered unquoted, single-quoted, command-substituted, comment-suffixed, `export`, unterminated quotes, and unsupported command contexts.
- [x] All four measured narrowing spellings plus the unsupported `export` form are rejected by the CI contract.
- [x] The live step's four assignments remain accepted exactly: empty initialization, pull-request base, `$before`, and `$merged`.
- [x] Ten findings-emitting templates materialised from their real fenced bytes with an active, complete five-field Handoff; no synthesized fallback was used.
- [x] The byte-exact revert probe reddened only `test_ci_runs_the_lossless_guard` and restored the target byte-for-byte.

**Edge cases:** A comment-only `# base=...` line is correctly ignored as non-executable; a comment-suffixed assignment is still extracted and rejected. A command-substitution payload containing a marker-writing command was parsed without creating the marker, proving the parser did not execute shell text.

**Architecture:** ✅ The contract derives the named workflow step, tokenizes only bounded physical lines, and fails closed on syntax outside its standalone-assignment grammar. The real ten templates, not reconstructed substitutes, are the Handoff subjects.

---

## Holistic audit

### Consistency across cards — ✅

The three mechanisms meet at clean boundaries and do not conflict: Markdown identity is normalised once, preview execution is authorised once, and CI assignment inspection is scoped once. No duplicate policy path or bypass was introduced.

### Regressions — ✅

- Focused Python: `python3 -m unittest tests.test_finding_guard tests.test_lightweight_contract` passed.
- Full Python: `python3 -m coverage run --branch -m unittest discover -s tests -t .` passed all 576 tests outside the sandbox.
- Environment detail: the first sandboxed run had exactly one error in `test_a_command_still_alive_at_close_cannot_outlive_the_restore`; sandboxed `ps` left `command-group` empty. The required unsandboxed rerun passed, so this is not a finding.
- Full Node: `npm run test` passed all 202 tests; `npm run test:coverage`, `npm run format:check`, and `npm run lint` passed.
- Dependency policy: the sandbox lacked DNS for the npm audit endpoint; the unsandboxed rerun was accepted with 0 advisory paths and 0 approved exceptions.
- Python formatting, lint, typing, shellcheck, payload budget, and the lossless lifecycle check all passed.

### Missed aspects — ✅

Every source intent in `CR-01` through `CR-06` is covered by IMPL-1 through IMPL-3. Per operator scope, the other 197 open refs were neither audited nor reclassified, and no new finding class was sought.

### Implementation cleanliness — ✅

Changes remain in the guide's layers, with the one reported seam-test adjustment matching the shared execution invariant. No debug code, inactive fallback, second parser, second execution site, or generated lifecycle state was introduced.

### Quality metrics — ✅

- `references/finding_guard.py`: 93% branch-aware coverage, above the 91% floor and above the implementation report's 92% measurement.
- `tools/*`: 89%, above the 83% repository floor.
- `refresh.js`: 96.84% branch coverage in the Node evidence transcript; the full executable-quality ratchet passed with an independently verifiable receipt.
- Mutation tooling is not configured. All three byte-exact revert probes matched their predicted set differences.

### Security & performance of new code — ✅

Manifest commands remain contained, Node-pinned, timeout-bounded, and additionally require invocation consent. CI shell text is tokenized without execution and unsupported forms fail closed. The reader-visible mask is linear over document content, preserves line count, and adds no I/O or persisted state.

## Recommendation

✅ **Implementation complete** — all three cards and all 15 DoD points are independently verified with no new findings. This iteration can close.

## Next step

Run `/redo-code-review` in a new session if a fresh whole-project audit is desired; it is outside this verification's explicitly limited scope.

## Handoff

- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md`, `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001-impl-report-20260807-1037.md`, `docs/audits/code-review-report-v12.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-1`, `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-2`, `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-3`
- State: `verified`
- Evidence: `e1e4e04f0e2d88bfc5fc2e24b1b8a01d4c0ec1c7`; full Python and Node suites, coverage gates, and three fresh-clone byte-exact revert probes
- Next: `none`
