# Implementation Verification Report — v10 critical closure

## Verification moment
- **Date:** 2026-08-03 10:30:05
- **Branch:** main
- **Commit:** 6606f86 — docs: implementation report for v10 critical closure [IMPL-1..IMPL-3]
- **Impl guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-impl-report-20260803-1021.md`
- **Source reports:** `docs/audits/code-review-report-v10.md` (CR-01, CR-02, CR-03; CR-04..CR-45 deliberately unplanned under the critical filter)
- **Reviewer:** Claude (impl-verify skill) — independent agent; verified rounds 1–2 of this chain, implemented nothing in any round
- **Toolkit version:** 5.4.1

Session-independence note: planning, implementation, and integration ran in one operator session
with role-separated agents; this verification is a fresh agent context. The fresh-session
requirement is satisfied through that fresh context, not a separate operator session.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 3 |
| ✅ Implemented | 3 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 11 |
| DoD points met | 11 (100%) |
| Tests required | 10 (2 rename unit, 5 fence unit, live-corpus integration, policy schema suite, checker-on-fresh-audit integration) |
| Tests existing | 10 |
| Tests passing | 108 / 108 Python, 69 / 69 Node |
| Branch coverage (changed files) | N/A — no Python coverage tooling; Node ratchet green via `npm run test` |
| Mutation score (changed files) | N/A tooling — 3 hand-built mutants: 2 killed exactly as the impl report claims, 1 survivor documented as IV-01 |
| New findings (holistic audit) | 1 |

## Completion score: 100%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md#IMPL-1` | verified | `8b9def9` verified at `6606f86`. My own scratch-repo CLI fixtures: committed pure `git mv` of a committed active artifact vs the pre-rename base → exit 1 naming the old path with a clean status (only the diff side can supply it); rename+edit in one commit → same; uncommitted rename and committed delete still caught; a committed rename outside the guarded directories stays exit 0. Dropping `--no-renames` in a scratch copy reddens exactly the two new rename tests (2 red / 38 green — the impl report's figure exact). All gates green |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md#IMPL-2` | verified | `8b9def9`. My own fixtures: a quoted `## Card verification` inside a ```` ```markdown ```` fence with a real Handoff closes nothing — `check` ok and `open` still lists both committed findings; quoted Findings mints no identity (no CR-55 anywhere); quoted Handoff activates nothing; an unclosed fence swallows to EOF; a 2-space-indented `~~~` fence hides rows; a wrapped prose line starting with a column-0 backtick run opens no fence, and the live v10 guide itself still parses to its 3 cards with an active error-free Handoff. Unwiring `_visible_lines` reddens exactly the five fence tests (5 red / 35 green — exact); the live corpus is derivation-identical with and without the filter (65 findings / 23 cards, byte-identical `open` output). See IV-01: the one-token opener rule itself has no unit test |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md#IMPL-3` | verified | `8b9def9`. I ran `npm audit --json` fresh: the only advisory source is 1119441, and `node quality/check-npm-audit.js` on that capture exits 0 — "accepted 1 advisory paths with 1 approved exceptions" — through the live policy, whose entry carries all seven checker-enforced fields (id 1119441, owner Mateusz Koślacz, expires 2026-09-30 > today, reviewed_at 2026-08-03, package/path/reason). `npm run test` 69/69, Prettier and ESLint clean; vs `8a9080b` only the policy file and its test changed — package.json and the lockfile untouched. The decoupled CLI cases still exercise `UNAPPROVED_ADVISORY` and `AUDIT_UNAVAILABLE` against a temp empty-policy fixture, and CI still enforces the live policy every run (`.github/workflows/*: node quality/check-npm-audit.js "$NPM_AUDIT_RAW"`, default live policy path) |

---

## Per-card verification

### IMPL-1 — Enumerate both ends of committed renames in the immutability guard ✅

**Status:** A committed `git mv` of a committed lifecycle artifact now fails `check` naming the
vanished source; nothing else about the change surface moved.

**DoD checklist:**
- [x] Committed rename fails naming the old path — `--no-renames` at
      `references/finding_guard.py:474` with the docstring stating why (`:457-465`); shipped test
      `test_rejects_a_committed_rename_of_a_committed_artifact`
      (`tests/test_finding_guard.py:536`) plus my own fixture R1: exit 1,
      "committed lifecycle artifact is immutable" on the old path, `git status` clean (proving the
      status side cannot have supplied it).
- [x] Uncommitted-rename and committed-delete behavior unchanged — my fixtures R3 (uncommitted
      `git mv` → exit 1 naming the old path) and R4 (committed `git rm` vs pre-delete base →
      exit 1); the pre-existing rename/delete tests are green in the 108.
- [x] Reverting only the flag turns the new test red — my mutant M1 (the `"--no-renames",` line
      removed in a scratch copy): exactly the two new rename tests red, 38 green.
- [x] Full Python gates pass — run by me at `6606f86`: 108/108 unittest, `check --base HEAD` ok
      (65 findings / 23 cards), payload budget ok (largest 38,729 B), `ruff format --check`
      379 files, `ruff check` clean, `mypy` clean.

**Edge cases:**
- ✅ Rename with content edits in one commit — my fixture R2 (R+M semantics): exit 1 naming the old
  path; shipped test `test_rejects_a_committed_rename_with_edits_in_one_commit`.
- ✅ Renames outside the guarded directories stay irrelevant — my fixture R5 (committed
  `README.md` → `README2.md`): exit 0.

**Architecture:** ✅ One flag plus one docstring in the single enumeration point
(`_changed_paths`); the status-side parsing (`_status_paths`) is untouched and still reports both
rename ends, as its own docstring says.

---

### IMPL-2 — Stop parsing fenced code blocks as lifecycle state ✅

**Status:** Quoted lifecycle tables create no identity on either read path; the CR-02
silent-closure probe is dead, and the committed corpus parses identically to before the filter.

**DoD checklist:**
- [x] The probe document no longer closes the card — `_visible_lines`
      (`references/finding_guard.py:84-118`) wired into both read paths (`parse_artifact:299`,
      `_active_at_ref:506`); shipped test `test_a_quoted_card_verification_closes_nothing` plus my
      fixture F1: with a committed source+guide and the quote document added, `check` exits 0 and
      `open` still lists both findings (2/2) — no phantom verification.
- [x] Fenced Findings/Handoff variants parse to nothing; live corpus unchanged — my fixtures F2
      (no CR-55 identity), F3 (Handoff inert), F4 (unclosed fence swallows to EOF), F5 (indented
      tilde); shipped tests cover the same five shapes. Corpus: I ran `check` and `open` on the
      live repository with the filter unwired in a scratch copy and with the shipped guard —
      identical `ok (65 findings, 23 cards)` and byte-identical `open` output, so the filter
      changes nothing outside fences. (The guide's DoD wrote "65 / 20 cards" — stale by its own 3
      cards, as the impl report's warning discloses; the operative criterion holds at 65/23.)
- [x] Reverting only the fence filter turns the new tests red — my mutant M2 (both
      `_visible_lines` call sites unwired): exactly the five fence tests red, 35 green.
- [x] Full Python gates pass — as above, run by me.

**Edge cases:**
- ✅ Indented fences up to 3 spaces — the `^ {0,3}` tolerance (`:81`), pinned by the 2-space tilde
  fixture (shipped and mine); a 4-space marker is indented code and stays visible.
- ✅ Inline code-span markers out of scope — documented in the docstring (`:100-102`) as a
  line-level-scan boundary, exactly as the card asked.
- ✅ One-token opener rule (implementation deviation, disclosed): a column-0 wrapped prose line
  starting with a backtick run plus more words opens no fence — my fixture F6 parses its real
  findings normally, and the live v10 guide (which contains exactly one such line) parses to 3
  cards, active Handoff, zero errors, with every raw line visible. A naive any-rest opener in a
  scratch copy makes the live-repo `check` fail with three missing-source-card errors — the
  measured deviation the impl report describes is real and the shipped rule is what keeps the
  corpus alive. However: that naive-opener mutant survives all 40 module tests (and the full 108)
  — the rule's only regression guard is the committed corpus, recorded as IV-01.

**Architecture:** ✅ One stdlib helper applied at both read boundaries; docstring states the
invariant, the deliberate narrowness vs CommonMark, and the load-bearing one-token rule. No other
consumer of the raw lines exists (`_section`, `_finding_sections`, and friends all receive the
filtered list).

---

### IMPL-3 — Unblock the npm-audit gate with a reviewed exception ✅

**Status:** The gate passes on today's tree through one reviewed, owned, expiring exception; the
dependency pin is untouched and the CLI test suite no longer couples to the live policy.

**DoD checklist:**
- [x] Checker exits 0 on a fresh audit with the exception recorded — I captured `npm audit --json`
      fresh (advisory sources present: exactly `1119441`, reached via the `firebase-admin@13.10.0`
      transitive chain) and ran `node quality/check-npm-audit.js` on it against the default live
      policy: exit 0, "npm audit policy accepted 1 advisory paths with 1 approved exceptions".
- [x] `npm run test` green; no dependency files changed — 69/69 pass; Prettier "All matched files
      use Prettier code style!", ESLint clean with `--max-warnings=0`;
      `git diff 8a9080b 6606f86 --name-only -- design-prototype` lists exactly
      `quality/npm-audit-policy.json` and `test/quality/npm-audit-policy.test.js` — no
      package.json, no lockfile.
- [x] The entry carries owner and expiry — all seven `POLICY_FIELDS` the checker enforces are
      present (`expires: 2026-09-30`, future-dated; `owner: Mateusz Koślacz`;
      `reviewed_at: 2026-08-03`; id/package/path/reason), and my fresh-audit run validated the live
      entry through the checker's own schema path.

**Edge cases:**
- ✅ Additional advisories at run time — none: the fresh capture's advisory-source set is exactly
  `{1119441}`, so the stop-and-report branch was not triggered and no blanket exception exists.

**Deviation check (orchestrator-decoupled CLI tests):** the four CLI cases now build a temp
empty-policy fixture instead of reading the live `npm-audit-policy.json`, with a comment stating
why; the diff shows `UNAPPROVED_ADVISORY` and `AUDIT_UNAVAILABLE` assertions intact against fixture
audits, so both refusal paths stay exercised. The trade-off is sound because CI still runs the
checker against the real audit output and live policy on every push
(`design-prototype` workflow, "Enforce npm audit policy" step) — the live file is validated where
it matters, and a legitimate exception no longer reddens fixture-based tests. The new CLAUDE.md
gotcha documents exactly this.

**Architecture:** ✅ Policy-file change plus the test decoupling; the checker itself is untouched.

---

## Holistic audit

### Consistency across cards — ✅
IMPL-1 and IMPL-2 live in disjoint functions of the same module and their tests are disjoint (2 vs
5, proven by the surgical mutants reddening exactly their own sets). IMPL-3 touches nothing the
other cards read. No duplication introduced.

### Regressions — ✅
108/108 Python and 69/69 Node at `6606f86`; `check --base HEAD` ok (65 findings, 23 cards);
payload budget, ruff format (379 files), ruff check, mypy, Prettier, ESLint all clean. The full
downgrade-guard matrix from my rounds 1–2 is inside the 108 and green. Pre-verification `open`
derives 45/65 open — the 42 deliberately unplanned CR-04..CR-45 plus CR-01..03 in `not verified`
state, which this report's three `verified` rows close to exactly 42.

### Missed aspects — ✅
CR-01/CR-02/CR-03 recommendations are implemented as written (flag + regression test; ~10-line
stdlib strip + five regression fixtures; one reviewed exception in the pinned schema). CR-04..45
remain open by the guide's explicit critical-only filter — deliberate, not silent: they stay
addressable in the source report and derive as `unplanned`.

### Implementation cleanliness — ✅
No debug leftovers, commented-out code, or TODOs in `8b9def9`. CHANGELOG 5.4.1 describes all three
fixes with card and source markers; version.txt and the CLAUDE.md Current-state version track the
bump; both new CLAUDE.md gotchas (fence one-token rule; npm CLI test decoupling) match the
implemented behavior I probed. The impl report's quantitative claims all reproduce: base `d231b8d`
is `8b9def9`'s parent; 101→108 Python (+7: 2 rename + 5 fence); "2 red / 38 green" and
"5 red / 35 green" exact under my own mutants; 65/23 corpus; 69/69 Node; its warning about the
guide's stale "20 cards" figure is honest and correct.

### Quality metrics — ⚠️ (tooling, not the change)
No Python coverage/mutation tooling; my three hand-built mutants stand in. Two were killed exactly
as claimed. The third — a naive any-rest fence opener — survives the entire unit suite and is
caught only by the committed corpus through `check` (the v10 guide's single wrapped-prose backtick
line): recorded as IV-01, because the docstring calls the one-token rule load-bearing and this
checker also runs against other repositories, where no such corpus line exists to catch the
regression.

### Security & performance of new code — ✅
The fence filter is a single linear pass with one compiled regex per line; suite runtime moved
~6.6 s for 108 tests (was ~5.7 s for 101) — proportional, not regressive. `--no-renames` only
disables rename coalescing; no new subprocess surface. The audit exception is scoped to one
advisory id, one package path, expiring, and CI re-validates it on every push.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Missing test | 💡 low | IMPL-2 | `references/finding_guard.py:81`, `:105-108`; `tests/test_finding_guard.py` (fence fixtures) | The one-token fence-opener rule is load-bearing (the docstring says so; a looser opener disarms the live v10 guide's Handoff and `check` on this repository fails with three missing-source-card errors) — but no unit test pins it. My naive any-rest opener mutant survives all 40 module tests and the full 108-test suite; the only guard is the committed corpus, an incidental property of this one repository. `finding_guard.py` ships as a portable reference and runs against other repositories, where no wrapped-prose backtick line exists to catch the regression, so the loosening would be silent there — the recorded narrow-guard-lesson class (guard derived from files that happen to be correct, not from the invariant). Behavior today is correct; only the regression guard is missing. | Add one unit fixture beside the five fence tests: a document with a column-0 wrapped prose line starting with a backtick run followed by more words, then real `## Findings`/`## Handoff`; assert the state parses (findings present, artifact active). The F6 shape in this round's verification is a ready template; it reddens under the naive opener and passes under the shipped rule. |

## Recommendation

- ⚠️ **Requires fixes** — 1 low finding to address. All three cards are verified: every DoD point
  holds under independently built fixtures, both claimed mutants kill exactly as reported, and the
  fresh-audit gate passes end to end. IV-01 is a test-coverage hardening for a rule the fix itself
  proved load-bearing; it can ride the CR-04..CR-45 triage rather than demanding its own round. Run
  `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md`
  to turn it into a card, or fold it into the next planned batch.

## Next step

`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md`
in a new session (alone or batched with the CR-04..CR-45 triage), then `/start-impl`.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-impl-report-20260803-1021.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md#{IMPL-1,IMPL-2,IMPL-3}`, `IV-01`
- State: `verified`
- Evidence: `8b9def9 verified at 6606f86; 108/108 Python and 69/69 Node run by me; finding_guard check --base HEAD ok (65/23); payload budget, ruff format/check, mypy, Prettier, ESLint clean; own scratch fixtures reproduce every DoD scenario (committed rename both pure and with edits, uncommitted rename, committed delete, out-of-scope rename, five fence shapes, wrapped-prose one-token case, live v10 guide parse); fresh npm audit accepted with the reviewed 1119441 exception; mutants: --no-renames drop → exactly 2 red, fence unwire → exactly 5 red, naive opener survives the suite and is caught only by the corpus (IV-01)`
- Next: `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md`
