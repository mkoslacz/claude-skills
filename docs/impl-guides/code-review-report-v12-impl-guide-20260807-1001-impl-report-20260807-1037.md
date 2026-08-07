# Implementation Report — v12 critical convergence

## Summary

- **Source guide:** `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md`
- **Source report:** `docs/audits/code-review-report-v12.md`
- **Result commits:** `8ed8823`, `f93c641`, `fe26ff9`
- **Toolkit version:** 7.1.0
- **Runtime and workspace mode:** Codex collaboration `spawn_agent`; shared working directory, selected because this runtime call exposes per-agent model and reasoning effort but no workspace-isolation parameter. The orchestrator serially integrated the disjoint workstreams.
- **Reasoning tier applied:** Workstream B / `IMPL-2`: `standard` → `gpt-5.6-sol` at `high`, per-agent. Workstream A / `IMPL-1`: `high` → `gpt-5.6-sol` at `xhigh`, per-agent. Workstream C / `IMPL-3`: `high` → `gpt-5.6-sol` at `xhigh`, per-agent. No tier degraded, no mixed bundles, and no off-table resolution.
- **Agent bases:** B reported `11a145eb94f028ecd591f3e5da5b842bda99466a`; A and C each reported `8ed882338c19cb40f2ff3126b1f0759e102a4b18`; A's integration-regression correction reported `f93c641d3193d0b6421cfa192c3c7a8ec4af6032`. Every base matched its assigned round.
- **Baseline tests:** Python 571; Node 200.
- **Final tests:** Python 576; Node 202 (+5 Python top-level tests, +2 Node tests).
- **Branch coverage (changed files):** `references/finding_guard.py` 92%; Node coverage is measured by the repository coverage gate.
- **Mutation score (changed files):** N/A — no mutation-test runner is configured; byte-exact revert probes are recorded below.
- **Total cards:** 3 | ✅ 3 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.
- **Version:** not bumped. This is a security/contract fix; version-bump authority remains with the operator.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-1` | implemented | `f93c641`, `fe26ff9`; `python3 -m unittest tests.test_finding_guard` and `PROBE-IMPL-1` |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-2` | implemented | `8ed8823`; `npm run test` and `PROBE-IMPL-2` |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-3` | implemented | `f93c641`; `python3 -m unittest tests.test_lightweight_contract` and `PROBE-IMPL-3` |

`IMPL-1` keeps CommonMark as the block parser and gives every lifecycle identity reader one line-preserving reader-visible representation. HTML comments and exact two-tilde strikethrough no longer mint or close identity in findings, decisions, results, verification, effects, Handoff, Git-state reads, or naming residue. Longer `~~~` literals stay visible rather than becoming false cross-document strike delimiters; the existing multi-token fence and sub-root contracts remain live.

`IMPL-2` requires invocation opt-in for both prototype-owned preview-command routes. The manifest route retains its contained script, pinned Node executable, and timeout, but carries the same `requiresOptIn` plan property and refusal reporting as the package route. The adjacent seam contract was minimally updated because it otherwise asserted the obsolete bypass.

`IMPL-3` preserves the real materialisation check for all findings-emitting templates. Its CI contract now parses the named workflow step as bounded shell syntax, extracts every standalone `base=` assignment, and refuses an unsupported effective form instead of silently omitting it. The four approved live values remain exact.

## Probe results

Every probe was run serially by the integrator in a fresh `git clone --local`. The clone carried the committed round result; each target was restored byte-for-byte and the clone was deleted before the next probe. `Reddened` is only the set difference against the same command's green baseline.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|---|---|---|---|---|---|---|
| `PROBE-IMPL-1` | `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-1` | `references/finding_guard.py` | `PROBE-IMPL-1 exact payload below` | `python3 tools/probe_runner.py --spec probe.json --root .` | match | `test_a_naming_cell_holds_the_card_and_nothing_else`, `test_a_struck_decision_ref_closes_nothing_but_a_visible_ref_beside_it_does`, `test_an_inline_hidden_decision_closes_nothing_but_a_visible_ref_beside_it_does`, `test_an_inline_hidden_verification_closes_nothing_but_a_visible_ref_beside_it_does`, `test_reader_visible_masking_preserves_every_source_line`, `test_tilde_fence_literals_do_not_mask_a_card_between_them` |
| `PROBE-IMPL-2` | `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-2` | `design-prototype/tools/refresh.js` | `PROBE-IMPL-2 exact payload below` | `node --test test/refresh/refresh-manifest-execution.test.js` | match | `a contained prototype.json script cannot run without the operator opt-in` |
| `PROBE-IMPL-3` | `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#IMPL-3` | `tests/test_lightweight_contract.py` | `PROBE-IMPL-3 exact payload below` | `python3 tools/probe_runner.py --spec probe.json --root .` | match | `test_ci_runs_the_lossless_guard` |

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

`tools/probe_runner.py` correctly refuses Node output because it proves collection only from `unittest` completion lines. The integrator therefore used the documented Node route: baseline, byte-exact mutation, the same Node command, set difference, restore, and `cmp` before removing the clone.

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

## Architectural changes

- One reader-visible lifecycle projection now follows the CommonMark block decision everywhere that a ref can become identity.
- Preview execution is authorized at the shared plan gate, independently of whether containment narrows its program and script path.
- The CI contract converts `base=` from a narrow-spelling assertion into a bounded, fail-closed parsed class.

## Warnings

None.

## CLAUDE.md Changes Made

- Added the reader-visible projection, shared preview opt-in, and fail-closed CI-base parser as current project conventions.

## Deviations from plan

- `IMPL-2` required a minimal update to `design-prototype/tools/test/refresh/refresh-seam.test.js`, which was outside its agent's two-file ownership list. It was an existing contract asserting the obsolete no-opt-in behavior; the integrator changed only those assertions after the agent reported them.
- The Node probe was measured manually in its isolated clone because the repository's validating runner intentionally recognises only `unittest` collection; no Python test name was fabricated.
- The first staged full guard exposed an over-broad strikethrough delimiter in `IMPL-1`; `fe26ff9` narrows it to exactly two tildes and adds the real `~~~`-literal regression fixture. No historical lifecycle artifact was edited.

## Failed / skipped cards

None.

## Follow-up

- Run `/impl-verify docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md` in a fresh context.

## Handoff

- Source: `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md`
- Scope: `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md#{IMPL-1,IMPL-2,IMPL-3}`
- State: `implemented`
- Evidence: `8ed8823`, `f93c641`, `fe26ff9`; serial byte-exact revert probes and full Python/Node suites
- Next: `/impl-verify docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md`
