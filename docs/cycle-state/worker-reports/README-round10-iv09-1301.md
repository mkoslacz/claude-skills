IMPL-12 (`docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09`) —
the card's own reading, re-run verbatim from the repository root, 2026-09-06:

```text
python3 -c "import pathlib;g=sorted(pathlib.Path('docs/impl-guides').glob('code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-impl-report-*.md'));print({'implementation_report_exists_for_the_1152_guide':len(g)>0,'control_guide_exists':pathlib.Path('docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152.md').exists()})"
```

Output:

```text
{'implementation_report_exists_for_the_1152_guide': True, 'control_guide_exists': True}
```

This equals the `Value at emission` recorded on the card byte for byte.

**The report:** `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-impl-report-20260805-1259.md`.

**Its adding commit:** `1bc8d4f` (`git log --diff-filter=A --format=%h -- <path>`), `2026-08-05T13:02:51+02:00`, message
"docs: the late implementation report, and the verification that names the parser decision
[IMPL-1..IMPL-3, IV-01..IV-15]".

**Order against the IV:** the verify-report that carries IV-09
(`…-1152-verify-report-20260805-1301.md`) was added in that **same commit**, `1bc8d4f`. Neither
file predates the other in Git history — both were authored and committed together. The commit
message itself frames the pairing: "The implementation report is late... Writing it now does not
undo the gap; the gap is recorded rather than quietly closed." IV-09's own emitting commit was
`f68f131` (`2026-08-05T12:26:32+02:00`, ~36 minutes earlier) — the code change IV-09 measured
having no report at the time. The report that answers IV-09 arrived bundled with the very
verification that raised it, not after it as a separate later commit.

**The three deletions, quoted verbatim from the report's `## Tests removed — three, each with its
reason` section, each with the invariant it carried:**

1. `test_a_multi_token_candidate_needs_a_matching_closer_to_open` — "existed solely to pin the
   delimitation lookahead across five ways a later marker can fail to be a closer. Its one
   surviving assertion (a *closed* multi-token fence quotes its contents) is carried by
   `test_a_multi_token_info_string_opens_a_fence`, which is kept."
2. `test_an_indented_wrapped_prose_line_still_opens_no_fence` — "pinned the rule `IMPL-1` retires.
   Its indentation coverage survives in the `INDENTED_FENCE`, `LIST_ITEM_FENCE`, `TAB_FENCE` and
   `COLUMN_ZERO_FENCE_WITH_INNER_MARKER` tests; its artifact half is **inverted, not lost** — the
   same fixture is now a subject of `test_a_report_a_fence_swallowed_is_refused_by_name`."
3. `test_wrapped_prose_starting_with_backticks_does_not_open_a_fence` — "the same retired rule at
   artifact level. Fixture retained and reused by the new refusal test."

No deletion is missing — all three carry a named invariant and where it now lives.

**The deletion that DID weaken the suite** (which the IV-09 context names as "finding 2" and which
step 3 of `IMPL-1` was written to catch) is separately called out in the report, right after the
three-item list: "**One of those deletions did take coverage with it, and the verification found
it.** Deleting `and not match.group(\"info\")` from `_is_closer` reddens **nothing** at `f68f131`;
at `b546871` it reddened exactly one subcase of the test removed in (1). That condition now has no
guard. It is recorded as a finding of the verification round rather than repaired here" — i.e. the
weakening deletion is item 1 above, and the report names it explicitly rather than burying it.

**Conclusion:** the report meets IV-09's first ask (it exists, and names all three deletions
individually with their invariants, including the one that weakened coverage). It arrived in the
same commit as the verification that raised IV-09, not strictly after it — a nuance the card's own
"if the report predates the IV" edge case did not anticipate (same-commit rather than either
ordering), recorded here rather than forced into one of the two stated cases.
