# Latest Changes Review — lightweight text workflow + derived finding graph

*claude-skills v5.1.0*

**Scope:** last 2 code-changing commits — `f1f4cad` "refactor: replace lineage graph with
lightweight text workflow" (238 files, +1,993/−84,298) and `37c5d90` "feat: add lossless derived
finding graph" (25 files, +1,086/−171); working tree clean. Requested focus: the derived finding
graph as an issue-tracking mechanism (optimality, ROI, design quality, skill length, fitness).
**Diff size:** 263 file changes, +3,079/−84,469 lines net across both commits
**Areas reviewed:** 1 (Quality), 3 (Duplication), 4 (Tests), 7 (Error Handling), 9 (Readability),
16 (Bloat), 17 (Quality Feedback Loop / CI)

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| LCR-01 | ⚠️ | references/finding_guard.py:454-459 | Verification outcomes are unioned across reports with no ordering. Once any report marks a card `verified`, a later re-verification marking it `failed`/`blocked` cannot reopen the source finding: closure only asks whether `verified` is among each card's outcomes. A regression found in a second verification round is silently hidden by `open` unless the verifier also emits a new IV row — the exact loss class the system promises to prevent. | Zero-code: state in `references/review-lifecycle.md` that union is optimistic and a downgrade of a previously verified card MUST emit an IV finding (impl-verify already has the IV channel); optionally have the guard error when a card's outcome set contains both `verified` and `failed`/`blocked` and the downgrading report emits no findings. Small-code alternative: require a later verification report to cite the prior one in Source and resolve latest-wins along that citation chain. |
| LCR-02 | ⚠️ | .github/workflows/tests.yml:28 | CI runs the guard with `--base HEAD^` and `fetch-depth: 2`. On `push` events this guards only the last commit: a multi-commit push with a buried edit of a committed lifecycle artifact passes CI, and later local checks compare against the new HEAD, so the mutation is never caught. (PR events are covered: the merge ref's `HEAD^` is the base branch, so the full PR diff is checked.) | For `push` events use `github.event.before` as the base (deepen the fetch or `git fetch --deepen`), falling back to `HEAD^` for branch-creation pushes where `before` is all zeros. |
| LCR-03 | ⚠️ | open-threads/SKILL.md:31-36 | Snapshot filename is day-granular (`open-threads-YYYYMMDD.md`) while the skill mandates rebuild on every run, a lossless check after saving, and the lifecycle mandates committing the artifact. The second run on the same day rewrites a committed artifact and the guard correctly fails with "immutable" — a documented workflow that deadlocks against its own integrity gate. | Minute-stamp the snapshot filename (`open-threads-YYYYMMDD-HHMM.md`), consistent with latest-changes-review. |
| LCR-04 | 💡 | references/finding_guard.py:494-497 | `check` without `--base` silently skips both the immutability guard and the "lifecycle rows require a complete Handoff" guard, printing a plain `ok`. A new findings file lacking a Handoff is invisible in that mode, so a bare `check` gives false comfort. | Print an explicit warning when `--base` is absent (or default it to `HEAD` when the root is a Git repository). |
| LCR-05 | 💡 | references/finding_guard.py:392 | Porcelain v1 status lines are parsed as `line[3:]`. Rename entries (`R  old -> new`) and quoted paths (spaces, special characters) yield bogus path strings that silently miss dictionary lookups. Tracked-file cases are still caught by the diff side; an untracked findings file with a quoted path escapes the Handoff guard. | Use `git status --porcelain=v1 -z` (or parse the rename arrow and unquote) before indexing. |
| LCR-06 | 💡 | redo-code-review/SKILL.md:20-24 | A persisting finding is re-emitted in each new audit under the same label but a new identity (`…-v{N}.md#CR-03`). Unless the follow-up guide cites every open recurrence, older identities stay `unplanned` forever and `open` output accumulates one duplicate per re-audit round. The multi-source card mechanism already supports the fix, but no skill instructs anyone to use it this way. | Add one line to redo-code-review (or impl-guide): a card addressing a persisting finding must cite all of its open recurrences across audit versions as sources. |
| LCR-07 | 💡 | tests/test_finding_guard.py:93-215 | No test covers `## Finding projection` parsing or validation (duplicate projection refs, "missing projected finding"), and the `unplanned`/`not attempted` open-states are never asserted. The merge-reviews/open-threads enforcement path is live but untested. | Add a projection fixture (merge report referencing source findings) asserting both error paths, and one `open` assertion covering `unplanned` and `not attempted`. |

## Design assessment (requested focus)

**Architecture.** The derived graph is the right call for this problem. The retired system died of
dual-write: Markdown artifacts and a persisted graph had to be kept in sync, and the sync machinery
grew to 16,577 runtime lines, a 496 KB instruction payload, sidecar transports, and receipts —
most of today's 17 commits before 19:45 were plumbing for it. The replacement stores nothing:
identity lives in committed Markdown (`path#ID`), Git supplies immutability and ordering, and the
518-line stdlib-only checker re-derives the graph in memory on demand. One source of truth, so the
failure mode that killed the predecessor is structurally impossible. Cross-validation is well
designed: Handoff Scope must equal the parsed section content, so a typo'd section heading surfaces
as a scope mismatch instead of a silent parse miss — the tool fails closed.

**Measured overhead.** `check --base HEAD` 0.44 s cold / `open` 0.07 s warm on this repo. Context
cost per skill invocation: the 5,134 B lifecycle contract (~1.3 k tokens) plus ~180 B average
inline wiring per SKILL.md (+3,174 B across all 18 skills at `37c5d90`). Per artifact: a ~130 B
Handoff block. The checker itself never enters context (script output is one line when clean).
Versus the retired system: total instruction payload 496,434 B → 238,590 B (−52%), −84,298 lines.

**Verdict on ROI.** The marginal cost of the tracking layer is roughly one short paragraph of
context per invocation and sub-second runtime; the benefit is a mechanical guarantee against silent
finding loss, which the commit history shows was a real, recurring failure. This lands as "warto":
cheap enough to keep permanently, and the guarantee cannot be replicated by discipline alone. The
remaining risk is semantic, not architectural — LCR-01/02/03 above.

**Skill length.** All 18 skills are within budget: total 238,590 B; 17 of 18 under the 30 KB
target; design-prototype at 38,729 B is the one documented waiver (under the 50 KB cap);
vault-review at 29,933 B sits 67 B below target and will cross on its next edit. The per-invocation
model (SKILL.md + on-demand references) keeps real context cost near the smallest useful size.

**Fitness.** The wiring is consistent: producer skills emit the exact ID families the guard parses
(`CR/LCR/PR/UX/CONV/LEG/VAULT/IV/OP`), outcome vocabularies in start-impl and impl-verify match the
guard's allowed sets, merge-reviews and open-threads emit projections instead of new identities,
open-threads delegates derivation to the checker instead of rebuilding its own graph, and
`test_lightweight_contract.py` pins all of this. The ledger currently derives to 0 findings /
0 cards — every legacy artifact is deliberately outside automatic state pending explicit `OP-nn`
import. This report is the first live entry and passed the guard it reviews.

## Summary

The reset plus derived graph is a sound trade: −52% instruction payload, zero persisted state, and
a sub-second fail-closed integrity gate replacing 84 k lines of machinery. No critical defects.
Three ⚠️ items deserve fixes — the verified-then-failed reopen gap (LCR-01), the CI base depth on
multi-commit pushes (LCR-02), and the open-threads same-day filename collision (LCR-03) — plus
four smaller hardening/test items.

⚠️ **Minor issues** — 7 items to consider. Proceed with awareness.

## Handoff
- Source: `operator request`
- Scope: `LCR-01, LCR-02, LCR-03, LCR-04, LCR-05, LCR-06, LCR-07`
- State: `reviewed`
- Evidence: `reviewed f1f4cad and 37c5d90 at 37c5d90; all Python gates pass (30 unit tests, guard, budget, ruff, mypy)`
- Next: `/impl-guide docs/audits/latest-changes-review-20260802-2214.md`
