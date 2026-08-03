# Implementation Report — latest-changes-review 20260802-2214 impl-guide

## Summary
- **Source guide:** `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md`
- **Source report:** `docs/audits/latest-changes-review-20260802-2214.md`
- **Result commit:** `b657c2d` (round commits `a314fe2`, `dfa7cbe`, `dbcecff`, `40872a1`, `a58b902`, `7043072`)
- **Toolkit version:** 5.2.0 (bumped from 5.1.0 this round)
- **Baseline tests:** 30
- **Final tests:** 47 (+17 new)
- **Branch coverage (changed files):** N/A — no Python coverage tooling is configured and none was
  added. An ad-hoc non-invasive measurement put `finding_guard.py` at 82% branch coverage from its
  own test module; this is informational and not a gate.
- **Mutation score (changed files):** N/A — no mutation tooling configured.
- **Total cards:** 7 | ✅ 7 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — the seven cards had distinct root causes and no two
  workstreams touched the same file.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-1` | implemented | `40872a1`; downgrade without an IV row errors and names only the changed artifact, verified end-to-end against a five-case Git fixture |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-2` | implemented | `a58b902`; `test_ci_runs_the_lossless_guard` proven load-bearing by deleting the guard step and observing the failure |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-3` | implemented | `7043072`; both day-only references replaced, grep confirms none remain outside `docs/` |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-4` | implemented | `dbcecff`; bare `check` on a mutated committed artifact now exits 1 where the pre-change script exited 0 with `ok` |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-5` | implemented | `dfa7cbe`; `git mv` of a committed artifact and untracked reports named `new finding.md` / `przegląd.md` all now error |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-6` | implemented | `7043072`; one instruction line in each of `impl-guide/SKILL.md` and `redo-code-review/SKILL.md`, both naming the multi-source mechanism |
| `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#IMPL-7` | implemented | `a314fe2`; 4 new tests, each error fixture isolated so neither masks the other |

Fix level: all seven inline (1 occurrence each), except IMPL-5 which was **inline + warning** —
see Warnings.

### Per-card notes

**IMPL-1 — verified-then-failed reopen gap.** Root cause: closure unions verification outcomes with
no ordering, so a later `failed`/`blocked` can never reopen a closed finding. Git's base comparison
is the only place temporal order exists, which is why the enforcement lives in `guard_changes()` and
not in `open_findings()`. `_silent_downgrades()` errors when a changed active artifact downgrades a
card that an **unchanged committed** artifact marked `verified` while emitting zero findings.
Contract text +4 lines (cap was 5), `impl-verify/SKILL.md` +2 lines. `open_findings()` is untouched
and a dedicated test pins the unchanged optimistic-union closure so the semantics cannot drift.
DoD 5/5.

**IMPL-2 — CI guard base.** Root cause: `fetch-depth: 2` plus a hardcoded `--base HEAD^` means CI
can only ever see one commit of a push. A "Compute lossless guard base" step now resolves
`github.event.before` on push events, verified reachable via `git cat-file -e`, falling back to
`HEAD^` for the all-zero SHA and for unreachable SHAs after a force push; `pull_request` and
`workflow_dispatch` keep `HEAD^`. Checkout deepened to `fetch-depth: 0`. All six base-selection
cases were exercised by extracting the embedded shell into a standalone script and running it
against a real repo. DoD 3/3.

**IMPL-3 — open-threads filename.** Root cause: an output filename less granular than the workflow's
rerun frequency deadlocks against the immutability guard. Minute-stamped in `open-threads/SKILL.md`
step 5 and `README.md`'s artifact table; the presentation-only H1 in the output template left alone
per the card's edge case. DoD 2/2.

**IMPL-4 — bare `check`.** Root cause: `--base` was optional and both Git-dependent guards were gated
on it. `_default_base()` probes `rev-parse --is-inside-work-tree`, then `rev-parse --verify --quiet
HEAD`; `check` defaults to `HEAD`, otherwise warns on stderr and exits 0 — which also covers the
zero-commit edge case. Help text updated. DoD 3/3.

**IMPL-5 — status/diff path parsing.** Root cause: Git quotes paths by default and encodes renames
as `R  old -> new`, so `line[3:]` produced bogus keys that silently missed every lookup.
`_status_paths()` reads `-z` NUL records, consuming the extra ORIG_PATH record after `R`/`C` and
adding both ends of a rename. Both integration tests were proven non-vacuous against the pre-change
parse. DoD 3/3.

**IMPL-6 — persisting findings cite all open recurrences.** Root cause: a persisting finding keeps
its label but gets a new `path#ID` identity per audit version, and nothing instructed a guide author
to bind the card to every open recurrence. One line added to `impl-guide/SKILL.md` Step 1 and one to
`redo-code-review/SKILL.md` GUIDELINES; both name the `**Source:**` mechanism, the `finding_guard.py
open` enumeration, and the edge case that a recurrence already closed by verification must not be
cited. DoD 2/2.

**IMPL-7 — projection and open-state coverage.** Root cause: `_parse_projection` and the
`unplanned`/`not attempted` branches shipped with zero coverage. Added a `MERGE` fixture mirroring
merge-reviews' real output shape plus 4 tests. Each error fixture was measured to raise exactly one
error, so neither masks the other. DoD 2/2.

## Independent verification performed by the orchestrator

Agent reports were not taken at face value. Beyond re-running the full gate suite in the main tree,
the following were reproduced directly against the merged result:

- Every cherry-picked commit was checked for correct parent (`4d6a783`) and for staying inside its
  workstream's file ownership before merging.
- `git mv` of a committed lifecycle artifact — the exact case
  `docs/audits/latest-changes-review-20260802-2226.md` documents as exiting 0 with `ok` — now errors
  with `committed lifecycle artifact is immutable`.
- Untracked findings files named `new finding.md` (space) and `przegląd.md` (non-ASCII) now raise
  `lifecycle rows require a complete Handoff`; both previously escaped the guard.
- The IMPL-1 downgrade rule was exercised across five states: committed-verified alone (ok),
  downgrade to `failed` without findings (error), the same downgrade carrying an `IV-01` row (ok),
  downgrade to `blocked` without findings (error), and the committed-failed → new-verified repair
  flow (ok). The error text names only the changed artifact, never the immutable committed one.

## Architectural changes

No new layer, dependency, or persisted state — the cost boundary in `references/review-lifecycle.md`
was respected in full. Three mechanisms were added inside the existing checker:

- `_status_paths()` — NUL-record parsing shared by the status side of `_changed_paths()`, with the
  diff side switched to `-z` in the same commit.
- `_default_base()` — work-tree and `HEAD` probe deciding what a bare invocation compares against.
- `_silent_downgrades()` — the only place in the system where temporal order between verification
  reports is available, and therefore where the reopen rule is enforceable.

The contract gained 4 lines and `impl-verify` 2, against a documented cap of 5 and 2. Total skill
payload moved 238,590 B → 239,219 B (+629 B, +0.26%); no skill crossed its target or cap.

## Warnings

- **Two-occurrence pattern, both fixed inline (IMPL-5).** The card named only the `git status` side,
  but `git diff --name-only` quotes non-ASCII paths too — the measured case was
  `"docs/audits/przegl\304\205d.md"`. A report filename with Polish characters would have produced a
  bogus key on *both* sides. Two occurrences, so both were fixed inline rather than extracting a
  mechanism; a third would justify extraction.
- **IMPL-1 checks findings presence, not content.** A downgrading report carrying an unrelated
  finding passes mechanically. This is the limitation the card explicitly accepted; the contract text
  carries the intent.
- **IMPL-1 is silent when both verifications land in the same change set**, since there is no
  committed `verified` side to compare against. Accepted by the card and pinned by a test.
- **Three skills share IMPL-6's defect class and were not touched**, being outside the card's named
  scope: `ux-review/SKILL.md`, `conversion-review/SKILL.md`, and `legal-review/SKILL.md` all document
  the same "preserve matching IDs across reruns" pattern with no instruction to cite open recurrences
  downstream. `vault-review` and `product-review` use stable IDs but showed no explicit
  preserve-across-rerun language; lower confidence, worth a look.
- **`vault-review` remains 67 B under the 30,000 B target** and will cross on its next edit.

## CLAUDE.md Changes Made

- **Lifecycle** — added a paragraph stating that closure is an optimistic union, that Git supplies
  the missing temporal order, and that a downgrading changed report must emit an `IV-nn` row.
- **Conventions** — added the persisting-finding multi-source rule (IMPL-6) and the general rule that
  a repeatable artifact carries a minute stamp, never a day stamp (the class IMPL-3 fixed for one
  filename).
- **Gotchas** — added the `check`-defaults-to-`HEAD` / `open`-never-defaults asymmetry and why it
  exists; the `-z` NUL-record requirement with the measured Polish-filename case; and the worktree
  `core.symlinks=false` trap that makes a healthy repo fail 18 symlink subtests.
- **Current state** — version `5.1.0` → `5.2.0`. `AGENTS.md` version line updated to match.

## Deviations from plan

- **IMPL-4 defaults the base for `check` only, not `open`.** Defaulting both would turn
  `finding_guard.py open --root .` — documented without `--base` in `references/review-lifecycle.md`
  and `open-threads/SKILL.md` — from a pure derivation into a gate that fails on any in-progress
  draft. The finding and the card title both scope to `check`. Pinned by
  `test_open_without_a_base_stays_a_pure_derivation`.
- **IMPL-5 also fixed the `git diff` side**, which the card did not name, because the same quoting
  defect applied there for non-ASCII paths. See Warnings.
- **IMPL-2 chose `fetch-depth: 0`** over an explicit `before`-SHA fetch. The card permitted either;
  the repo's history is small and the shallow depth was the root of the bug.
- No existing test was relaxed or weakened. No existing test invoked `main()` or the CLI, so IMPL-4's
  new default broke nothing.

## Failed / skipped cards

None. All seven cards were implemented.

## Out-of-scope findings observed

Two review reports were committed after this guide was written and are **not** covered by it. They
need their own `/impl-guide` run:

- `docs/audits/latest-changes-review-20260802-2226.md` — ❌ the planning/execution contract hardcodes
  Claude-only models and worktree isolation that Codex does not expose; ⚠️ deterministic output paths
  for `*-impl-guide.md`, `*-impl-report.md`, and `*-verify-report.md` hit the same immutability
  deadlock IMPL-3 fixed for `open-threads` alone; ⚠️ no behavioral evaluation layer for skill output
  quality. That report also reclassifies `#LCR-05` as medium, matching what IMPL-5 delivered.
- `docs/audits/latest-changes-review-20260802-2229.md` — ❌ `brain-memory` validates against
  `session_contract: 2` while the configured vault declares contract 3.

## Environment incident — stale worktree base

Two of three agents (Workstreams B and C) were provisioned worktrees checked out at `8c86eae`, a
lineage-era commit predating this entire pipeline, in which the guide and `references/finding_guard.py`
do not exist. Both detected it independently, confirmed `8c86eae` was a strict ancestor of the branch
tip on a clean tree, and ran `git merge --ff-only 4d6a783` inside their own worktree only. No work was
lost and no branch outside the worktree was touched; all three commits are parented on `4d6a783`,
which was verified before merging. No worktree loss occurred this round. Whatever provisions agent
worktrees should be checked — a silent stale base is a class of failure that would be very hard to
notice if an agent did not think to look.

## Suggested Memory Updates

Nothing personal was discovered this round that is not already recorded. The cost-boundary discipline
observed here (contract additions capped at 4–5 lines, no new dependency, deviations argued from
documented flows rather than taste) is consistent with the existing `iterative-caution` and
`question-arbitrary-defaults` memories rather than new information.

## Follow-up
- Run `/impl-verify docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md` in a fresh
  session to check DoD compliance independently.
- Run `/impl-guide docs/audits/latest-changes-review-20260802-2226.md` and
  `/impl-guide docs/audits/latest-changes-review-20260802-2229.md` for the out-of-scope findings above.

## Handoff
- Source: `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md`
- Scope: `docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7}`
- State: `implemented`
- Evidence: `b657c2d; python3 -m unittest discover -s tests -t . (47 tests, OK) and python3 references/finding_guard.py check --root . --base HEAD`
- Next: `/impl-verify docs/impl-guides/latest-changes-review-20260802-2214-impl-guide.md`
