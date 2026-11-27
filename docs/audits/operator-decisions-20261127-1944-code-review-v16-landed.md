# Operator decisions — code-review v16 landed: one read-only round_close replay asks Git each immutable question once

**Generated:** 2026-11-27 19:44:42
**Source:** Mateusz's messages in this session's chat on 2026-11-27, quoted verbatim: "D1-B" and "D2-A" to a /guide-me walkthrough (release after the round_close fix; review and fix how production `round_close` reads Git)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-356 | Route for `docs/audits/code-review-report-v16.md#CR-01`..`#CR-04`? | operator-confirmed `landed` fixes through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`), one commit: Mateusz chose "D2-A", review and fix the production `round_close` Git reads | the commit `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095` (its targeted gate: `Ran 4556 tests in 219.1s across 77 modules (0 failed)`) and its four `landed` rows | Mateusz ("D2-A", 2026-11-27) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/code-review-report-v16.md#CR-01` | landed | Mateusz (G-356) | landed (G-356): `worker_terminal_record.read_scope()` opens over `resume_machine` and `_source_subject`, and the full-SHA reads go through `scoped_read` | a read-only replay again repeats its full-SHA Git reads | `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095` | From the repository root run `python3 tools/git_spawn_census.py --module tests.test_round_close_outcome_recovery_2 --max-processes 1000000 --json`, field `git_processes` of the census record (the last stdout line) — an exact structural reading of the census JSON | At `162e1ef9d5b1c4b533e611c61afad80aff3951cd`: 21045. At `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095`: 13176 (all four repairs, which land in one commit) |
| `docs/audits/code-review-report-v16.md#CR-02` | landed | Mateusz (G-356) | landed (G-356): `_committed_text` reads HEAD and the path status from one `git status --porcelain=v2 --branch` | each committed-artifact read again starts separate HEAD and status reads | `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095` | From the repository root run `python3 tools/git_spawn_census.py --module tests.test_round_close_outcome_recovery --max-processes 1000000 --json`, field `git_processes` of the census record (the last stdout line) — an exact structural reading of the census JSON | At `162e1ef9d5b1c4b533e611c61afad80aff3951cd`: 20409. At `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095`: 12434 (all four repairs, which land in one commit) |
| `docs/audits/code-review-report-v16.md#CR-03` | landed | Mateusz (G-356) | landed (G-356): `context_packet._blob_at` reads an exact-path blob with one `cat-file --batch` | an exact committed blob again costs three Git processes | `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095` | From the repository root run `python3 tools/git_spawn_census.py --module tests.test_terminal_owner --max-processes 1000000 --json`, field `git_processes` of the census record (the last stdout line) — an exact structural reading of the census JSON | At `162e1ef9d5b1c4b533e611c61afad80aff3951cd`: 16072. At `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095`: 11935 (all four repairs, which land in one commit) |
| `docs/audits/code-review-report-v16.md#CR-04` | landed | Mateusz (G-356) | landed (G-356): `outcome_measurement_recovery._physical` lists its candidates with one `ls-tree -z` | a recovery source again lists each candidate separately | `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095` | The CR-04 `Read how` command of `docs/audits/code-review-report-v16.md` `## Expected effects`, run from the repository root: it prints the number of `ls-tree` calls one `_physical` call makes, by exact equality of the argv subcommand position — an exact structural reading | At `162e1ef9d5b1c4b533e611c61afad80aff3951cd`: 2. At `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095`: 1 |

## Handoff
- Source: `docs/audits/code-review-report-v16.md`
- Scope: `docs/audits/code-review-report-v16.md#CR-01`, `docs/audits/code-review-report-v16.md#CR-02`, `docs/audits/code-review-report-v16.md#CR-03`, `docs/audits/code-review-report-v16.md#CR-04`
- State: `reviewed`
- Evidence: `7c7e74e4988ef0d2d51fcb25ac6f2a4cc9e7a095`
- Next: `none`
