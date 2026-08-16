# Outcome Review — code-review-report-v13

## Review moment
- **Date:** 2026-08-17 01:20:00
- **Branch:** main
- **Commit:** 38ff3181b561c28f1b3823897432523b34a1a470 — docs: verify production-repo readiness round
- **Source report:** `docs/audits/code-review-report-v13.md`
- **Closing report:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
- **Guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
- **Findings:** 11 in source — 7 measured, 4 excluded (still open: 4)
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 8.1.1

Every value below was produced by running the finding's own `Read how` cell verbatim in this session
against the working tree at the commit named above. Nothing was taken from the guide, the
implementation report, or the closing report. The working tree carried one staged file from a
concurrent session (`docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118.md`)
and was otherwise clean; no measured observable reads that path. That concurrent session committed
it as `6e5d9647` while this report was being written, so `HEAD` has since moved one commit past the
one named above; the commit named above is the tree every reading here was actually taken against,
and `6e5d9647` adds only a planning document that no measured observable reads.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/code-review-report-v13.md#CR-01` | achieved | whether a target repository's configured `core.fsmonitor` program executes during a guard run | `EXECUTED` | `not executed` | the finding's `bash -c` hostile-`core.fsmonitor` repro, run verbatim |
| `docs/audits/code-review-report-v13.md#CR-02` | achieved | whether a five-field Handoff written with each CommonMark bullet marker activates its artifact | `- True`, `* False`, `+ False` | `- True`, `* True`, `+ True` | the finding's `python3 -c` three-marker `parse_artifact` probe, run verbatim |
| `docs/audits/code-review-report-v13.md#CR-03` | achieved | coverage floor lines declared in the published gate block | `2` | `4` | `grep -c "coverage report --include" CLAUDE.md` |
| `docs/audits/code-review-report-v13.md#CR-04` | achieved | source files the strict mypy gate actually opens | `Success: no issues found in 4 source files` | `Success: no issues found in 6 source files` | `python3 -m mypy 2>&1 \| tail -1` |
| `docs/audits/code-review-report-v13.md#CR-06` | achieved | stale skill-payload byte figures restated in CLAUDE.md | `2` | `0` | `grep -c '39,579 B\|29,947 B' CLAUDE.md` |
| `docs/audits/code-review-report-v13.md#CR-08` | C | core rules active on `_COMMONMARK` — the instance the finding's own recommendation requires to stay unchanged | inadmissible (recorded as `['normalize', 'block', 'inline', 'text_join']`) | inadmissible (reads `['normalize', 'block', 'inline', 'text_join']`, identical by construction) | this skill's admissibility check; the stated command was also run and is recorded above |
| `docs/audits/code-review-report-v13.md#CR-09` | achieved | what the guard prints when `git` cannot be resolved | `FileNotFoundError: [Errno 2] No such file or directory: 'git'` | `ERROR: git not found (No such file or directory)` | the finding's `bash -c` empty-`PATH` repro, run verbatim |

This table is **not** parsed by the lossless checker and mints no identity: a row here with no
matching `EFF-nn` row below is lost work, except for a row explicitly marked `B — settled historical
baseline`. `achieved` rows carry nothing forward by definition; the one class C row is `EFF-01`.

### Why `CR-08` is class C and not class A

`CR-08`'s `Read how` reads `_COMMONMARK.core.ruler.get_active_rules()`. `CR-08`'s own
Recommendation says *"Keep `_COMMONMARK` exactly as it is — a test pins it against the library
preset — and add a second instance with the `inline` core rule disabled used only by
`_read_markdown`"*. The observable therefore reads the one object the finding's recommendation
forbids from changing: the value is `['normalize', 'block', 'inline', 'text_join']` whether the
recommendation was followed, ignored, or reversed. A third party following `Read how` and comparing
to `Value at emission` cannot decide whether the effect landed, which is exactly what
`references/review-lifecycle.md` calls inadmissible. The defect belongs to the finding, not to the
implementation.

Corroborating reading, taken only to show that class C is not concealing a class A: at this commit
`references/finding_guard.py` carries `_BLOCK_ONLY = MarkdownIt(PRESET)` with `_disable_inline`
applied (`references/finding_guard.py:242-243`) and `_read_markdown` builds its `StateCore` from
`_BLOCK_ONLY` (`references/finding_guard.py:321-323`);
`python3 -c "…print(g._BLOCK_ONLY.core.ruler.get_active_rules())"` prints
`['normalize', 'block', 'text_join']`. The recommendation landed. It is the effect claim that cannot
observe it. This classification was reached from the source report's own cells and the tree; the
closing report contains prose asserting the same conclusion, which was read as data and not relied
on.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/code-review-report-v13.md#CR-05` | still open — `unplanned`, no guide; the guide records it as an account-level operator gate | `finding_guard.py open` |
| `docs/audits/code-review-report-v13.md#CR-07` | still open — `unplanned`, no guide (below the round's `medium` floor) | `finding_guard.py open` |
| `docs/audits/code-review-report-v13.md#CR-10` | still open — `unplanned`, no guide (below the round's `medium` floor) | `finding_guard.py open` |
| `docs/audits/code-review-report-v13.md#CR-11` | still open — `unplanned`, no guide (below the round's `medium` floor) | `finding_guard.py open` |

Reconciliation: 7 measured + 4 excluded = 11, the source report's full finding list
(`CR-01`…`CR-11`). No finding is in neither list.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | 💡 low | `docs/audits/code-review-report-v13.md#CR-08` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-04` | The expected effect reads `_COMMONMARK`'s active core rules, but the finding's own recommendation requires `_COMMONMARK` to stay byte-identical to the library preset. The reading is `['normalize', 'block', 'inline', 'text_join']` at emission and the same now, and would be the same had nothing been done at all — the observable could not move by construction, so the closure carries no falsifiable effect claim. The card was built as specified and the second parser instance exists. | Re-emit the performance question with an admissible observable — the reader's own parser (`_BLOCK_ONLY.core.ruler.get_active_rules()`), or the corpus-equivalence guard as a revert probe — or record an operator decision. Do not edit the committed `CR-08` row. Severity is `💡 low` because the recommendation demonstrably landed and is guarded by two tests; what is missing is the ability to read that from the effect claim. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-code-review-report-v13-20260817-0120.md#EFF-01` | the source finding carries an admissible expected effect | re-run this skill's admissibility check against `docs/audits/code-review-report-v13.md#CR-08`'s `## Expected effects` row | inadmissible |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Legacy historical-only EFF proposal (proposal only — no lifecycle state)

`finding_guard.py open --root .` still exposes two historical-only EFFs emitted before the
mutable-locus rule. They are not edited, reclassified, or decided here, and they are **not** in this
report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Next step

`/impl-guide docs/audits/outcome-review-code-review-report-v13-20260817-0120.md`

## Handoff
- Source: `docs/audits/code-review-report-v13.md`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
- Scope: `EFF-01`
- State: `reviewed`
- Evidence: `38ff3181b561c28f1b3823897432523b34a1a470`; `CR-01` hostile-`core.fsmonitor` repro → `not executed`; `CR-02` three-marker `parse_artifact` probe → `- True / * True / + True`; `grep -c "coverage report --include" CLAUDE.md` → `4`; `python3 -m mypy 2>&1 | tail -1` → `Success: no issues found in 6 source files`; `grep -c '39,579 B\|29,947 B' CLAUDE.md` → `0`; `python3 -c "…print(g._COMMONMARK.core.ruler.get_active_rules())"` → `['normalize', 'block', 'inline', 'text_join']` (unchanged by construction) with `_BLOCK_ONLY` → `['normalize', 'block', 'text_join']`; empty-`PATH` guard run → `ERROR: git not found (No such file or directory)`; `finding_guard.py open --root .` → `213 / 568` open, four `code-review-report-v13.md` refs among them
- Next: `/impl-guide docs/audits/outcome-review-code-review-report-v13-20260817-0120.md`
