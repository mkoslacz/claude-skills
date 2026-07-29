# Integration receipt — run closeout head move, 2026-07-29

- **Run:** `run_closeout_20260729` (`integration`)
- **Artifact:** `artifact_closeout_20260729` (`integration_receipt`)
- **Operation:** `manual_hotfix` — attemptless movement record
- **Expected head:** `sha256:2e4e33dc20fdbfee2d7c13d65086419c84cf317b8a083922d87fcce93f817baa`
- **Result head:** `sha256:1c09247181a6c621d614ba0471871c994c8970d0ef2c3fdb873719b84fc6c97c`
- **Manifest:** `.review-lineage/pending/run_closeout_20260729.snapshot.json`, `verify-snapshot` → `complete`
- **Git commit holding the result tree:** `699763fde252422c38a2b8071ae0518da32ffb5c`

## What moved the code

One file: `CLAUDE.md`, and only its Known Issues counts.

The 2026-07-29 implementation run did its mandatory `CLAUDE.md` update **before**
its last round commit, exactly as `### The last snapshot follows the last in-scope
write` requires, and the numbers it wrote were correct at that moment: 105 cases,
12 open.

Then the run registered its implementation report and — following the instruction
this same run had just added to `start-impl/SKILL.md` — admitted the report's own
`## Findings` table with `ingest-findings --artifact-file`. That opened **8 new
cases**, taking the graph to 113 cases and 20 open, which made the freshly
written Known Issues numbers stale within minutes of being written.

| Value | Written before the round commit | True after self-admission |
|---|---|---|
| total cases | 105 | 113 |
| `open` | 12 | 20 |

Updating them is a write inside the audited tree after the head was pinned, so it
moves the head. Recording it here is cheaper than leaving `/impl-verify` to open
on `STALE_CODE_HEAD` for a change this run made.

## The ordering tension this exposes, stated for the next artifact

`### The last snapshot follows the last in-scope write` and the new
"**This run admits that table itself**, immediately after registering the report"
step cannot both be satisfied when the project keeps its Known Issues counts
inside the audited tree:

- The report must be registered after the round commit, because its digest covers
  bytes that describe that commit.
- Self-admission must follow registration, because it reads the registered bytes.
- Self-admission changes the case counts.
- The case counts live in `CLAUDE.md`, which is in the audited tree.

So the last in-scope write is necessarily *after* the last snapshot, by
construction, for any project whose `CLAUDE.md` states case counts. This receipt
is the honest resolution for this run. It is a real finding, and it arrived after
`art_impl_20260729`'s bytes were bound — so per
`### Collect the process findings before you finalize` it belongs to the next
artifact with a findings table, which is `/impl-verify`'s report. It is recorded
here so it is not lost in the gap.

## What this receipt asserts, and what it does not

It asserts that code arrived at `sha256:1c092471…` and that a canonical snapshot
in the active root's exact repository/component scope verifies against it. It is
attemptless — `attempt_ids` and `case_ids` are both empty — so it claims no
repair, closes no case, and is not an attempt. Documentation state is the whole of
the delta; no source file, test or skill procedure changed.
