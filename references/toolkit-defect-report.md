# Toolkit defect report

The report of `toolkit-repair` step 4, and of no other route. Resolve `{audit-directory}` with
`references/artifact-roots.md`, save as `{audit-directory}/toolkit-defect-report-v{N}.md`, and never
overwrite an older one. `N` follows the highest number of this series and of
`pragmatic-review-report-v*.md`, which held these reports before, in both roots.
`references/review-lifecycle.md` owns identities, Handoff and the lossless check;
`references/finding-class.md` owns the clauses.

```markdown
# Toolkit defect — v{N}

## Review moment
- **Date:** YYYY-MM-DD HH:MM:SS
- **Branch:** {branch}
- **Commit:** {SHA} — {message}
- **Scope:** {the diagnosed cause; the consumer, its version and its exact command}
- **Reviewer:** Claude (toolkit-repair skill)
- **Toolkit version:** {version from version.txt}

## Summary

3-5 sentences: which fact the toolkit decided wrongly, what that cost, and what the repair deletes.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 1 | ❌ crit. | `src/legacy/exporter.ts` | 812 LOC, `wc -l` | nothing — no importer. First found by: review. Class: retired exports go unused; sweep: `git grep -l "@deprecated" -- '*exporter.ts'`; instances: 3 | none found; `git log -S exporter` returns the 2023 import only | delete module and its exclusive tests |
| CR-02 | 5 | ⚠️ med. | `src/api/retry.ts:44` | a branch, 11 LOC | the `null` region path — but `Region` is non-optional at every callsite. First found by: consumer — a consumer session's refusal report. Class: null-region branch redundant; sweep: `git grep -n "region === null" -- '*.ts'`; instances: 3 | none found; searched `CLAUDE.md` and the declared audit roots. Prior fix: `docs/audits/pragmatic-review-report-v4.md#CR-01` — c: "removed the null-region branch from the client only" | remove branch |
| CR-03 | 8 | 💡 low | `src/index.ts` | 340 KB bundled on every start, `du -b dist/index.js` | nothing — the parser is used by one CLI flag. First found by: review. Class: parsers load lazily; sweep: `git grep -n "import .*parser" -- '*.ts'`; instances: 3 | none found | load it lazily behind flag |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/toolkit-defect-report-v{N}.md#CR-01` | deprecated exporter modules | `git grep -l "@deprecated" -- '*exporter.ts'` | 3 instances: `src/legacy/exporter.ts`, `src/legacy/csv-exporter.ts`, `scripts/xml-exporter.ts`; target: 0 |
| `docs/audits/toolkit-defect-report-v{N}.md#CR-02` | null-region branches | `git grep -n "region === null" -- '*.ts'` | 3 instances: `src/api/retry.ts:44`, `src/api/region.ts:19`, `scripts/fallback.ts:8`; target: 0 |
| `docs/audits/toolkit-defect-report-v{N}.md#CR-03` | eager parser imports | `git grep -n "import .*parser" -- '*.ts'` | 3 instances: `src/index.ts:4`, `src/index.ts:8`, `scripts/cli.ts:13`; target: 0 |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `tools/probe_runner.py` | 430 LOC | five probes reported `mismatch` without measuring anything, and no test would catch its return | `CLAUDE.md` Gotchas |

## Additive recommendations found and dropped

{One line each, or `none`. They are named so the reader can route them, never carried as findings.}

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`
- State: `reviewed`
- Evidence: `{reviewed commit SHA}` or `uncommitted`
- Next: `/impl-guide docs/audits/toolkit-defect-report-v{N}.md`
```

When a row's `First found by` word is `consumer`, it also carries at least one `Prior fix:` clause, as
`CR-02` does: the earlier finding's ref, the relation letter and the quote that shows it, or
`Prior fix: none found —` with the census command that found none (`references/finding-class.md`).
