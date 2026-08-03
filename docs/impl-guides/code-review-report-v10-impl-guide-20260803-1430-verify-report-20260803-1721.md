# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-03 17:21:00
- **Branch:** main
- **Commit:** `41eb391` — chore: round 5 integration — context-budget re-record, v5.7.0 [post-impl]
- **Impl guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-impl-report-20260803-1531.md`
- **Source reports:** `docs/audits/code-review-report-v10.md`,
  `docs/audits/operator-findings-20260803-1410.md`, `docs/audits/operator-findings-20260803-1413.md`,
  `docs/audits/operator-findings-20260803-1424.md`,
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md`,
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.7.0

**Session independence.** Fresh session; no implementation context carried in. Every verdict below
rests on the tree at `41eb391`, on a re-run gate block, or on a probe this session executed — never
on the implementation report's own claim. Nine claims were probed adversarially (revert or mutant),
and one of them failed.

**Scope note.** The implementation report covers 35 cards across four guides executed as one round.
This verification covers the 27 cards of the guide named in the argument. `IMPL-28`..`IMPL-35`
(guides `…-1441.md`, `…-1449.md`, `…-1455.md`) remain unverified and are listed under
**Missed aspects** — a missing verification is not evidence of resolution.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 27 |
| ✅ Implemented | 26 (96%) |
| ⚠️ Partial | 1 (4%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (IMPL-11, counted as implemented) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 96 |
| DoD points met | 95 (99%) |
| Tests required (cards with `Test scenarios`) | 10 |
| Tests existing | 10 (100%) |
| Tests non-vacuous (revert/mutant probed) | 9 / 10 |
| Tests passing | 202 / 202 Python, 89 / 89 Node |
| Branch coverage (changed files) | `references/finding_guard.py` 84% (floor 82), `tools/*` 95% (floor 47) |
| Mutation score (changed files) | N/A — no mutation tool configured; 9 hand-built revert/mutant probes run instead |
| New findings (holistic audit) | 4 |

## Completion score: 98%

(26 × 1.0 + 1 × 0.5) / 27 = 98.1%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-1` | verified | `finding_guard.py:388-396` catches `UnicodeDecodeError`/`OSError` and names the path; 3 tests, both `check` and `open` covered |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-2` | verified | `_git` carries `timeout=60`; end-to-end probe with a wedged `git diff` → `ERROR: git diff timed out (60s)`, exit 1. See IV-02, IV-03 |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-3` | verified | `_validate_scope` docstring states the single-role assumption, the exemption it would create, and why no check was added |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-4` | verified | Mutant probe: `FENCE` → `(.*)$` reddens `test_wrapped_prose_starting_with_backticks_does_not_open_a_fence` and **nothing else** (1 failure / 202) |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-5` | verified | `doctor.sh:312` and `setup.sh:340` are byte-identical quoted forms; the one remaining `$bin` (`setup.sh:355`) sits inside a quoted string |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-6` | partial | Production fix correct (`frontmatter_block \| grep`), but the revert probe leaves the suite **green** — the guard is vacuous. IV-01 |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-7` | verified | Zero Polish in comment or English-reference positions; `setup.sh:173`'s product-copy block preserved; the one remaining Polish string in `review-areas.md:220` is a quoted translation example |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-8` | verified | `MCP_REMOTE_SCRIPT` absent from all code and tests (only `docs/` and CHANGELOG); the single-deployment decision comment is at `lib.sh:14-15` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-9` | verified | Probe: a scratch violation in `quality/evidence-utils.js` fails `format:check` (`[warn] quality/evidence-utils.js`), then reverted; both globs now name `quality/*.js` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-10` | verified | `minimum_tests` 89 = the 89 tests `npm run test` reports; the quality test's own `baseline()` floors at 50, independent of the shipped value |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-11` | verified | Implemented differently (`"./docs"`, not the card's non-working `"/docs"`), deviation recorded. Probe: a `.py` under the fixture `docs/` tree is now seen (99 files, root corpus still excluded) |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-12` | verified | `ruff==0.16.0`, `mypy==2.3.0`, `coverage==7.15.2`; re-measured live — every pin equals the resolving version |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-13` | verified | Additive `concurrency` block on `${{ github.workflow }}-${{ github.ref }}` with `cancel-in-progress`; triggers, jobs and permissions unchanged |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-14` | verified | `what_is_measured` records the over-count as a deliberate, reasoned decision; all five families re-recorded at integration |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-15` | verified | `"check implementation"` appears exactly once in the description; behaviour suite and payload budget green |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-16` | verified | Revert probe: dropping the `multi_guide` condition reddens `test_rejects_a_bare_id_downgrade_spanning_two_guides` and only that test |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-17` | verified | `strict = true` in `pyproject.toml`; `python3 -m mypy` → success on 3 files with no source change; the `tests/` decision recorded with its measured 66 errors |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-18` | verified | `Bash(git push*)` absent; `Bash(cp *)` and `Bash(cd *)` byte-identical and raised as an operator question; the pruning rule is in CLAUDE.md's Conventions |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-19` | verified | Probe: a scratch `.js` in `design-prototype/templates/` fails the real `npm run test:coverage` with `INVENTORY_UNFLOORED: … templates/zz-verify-probe.js`; both checkers import one `INVENTORY_ROOT` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-20` | verified | 20 → 25 briefs, one paraphrase per family; two honest `known_limit` records with measured scores; `claim_threshold` unchanged at 0.5; the escalation trigger is a concrete two-clause condition in `families.json` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-21` | verified | Revert probe: removing the dangling branch reddens `test_moved_repo_uninstall_removes_the_stale_links` and only that test; a foreign resolving link has its own guard |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-22` | verified | `--branch` and floors 82/47 identical across workflow, CLAUDE.md, AGENTS.md, README.md; three new tests now machine-check that identity — the invariant the card's own premise wrongly assumed was already guarded |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-23` | verified | `references/severity-mapping.md` maps six emitted vocabularies with stated rules for the two without a three-way split; `impl-guide/SKILL.md:26` cites it once and restates none of it |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-24` | verified | All 18 skills cite the reference once and name a target; the guard is glob-derived, probes non-vacuity **per skill** (all 18), and catches a scratch nineteenth skill through discovery |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-25` | verified | Ran the shipped `bare_tier_ranges` against real guides: 0 in this guide's plan, 4 in the committed 1211 guide — the rule is real and the check is correctly scoped away from immutable artifacts |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-26` | verified | `TARGET_EXEMPTIONS` carries one measured, dated, reasoned entry; `stale_exemptions` fails on a dead waiver; the hard cap takes no waiver; `design-prototype/SKILL.md` byte-identical as the exemption route requires |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-27` | verified | `load_guard` defined once, in `tests/support.py`; test-method count 202 at `cc3ca4d` and 202 at HEAD — no test lost; `support.py` is not collected by discovery |

---

## Per-card verification

Cards whose verification was mechanical (code present, DoD literal, gate green) are summarised in
the table above. The sections below carry the cards where the verification did work the table
cannot show — a probe, a deviation, or a defect.

### IMPL-4 — Pin the one-token fence-opener rule with its own test ✅

**Status:** Verified by executing the exact mutant the card names.

**DoD checklist:**
- [x] The new test passes on the shipped `FENCE` — `tests/test_finding_guard.py:1529`
- [x] The naive any-rest mutant reddens **this test specifically** — replaced
      `^ {0,3}(\`{3,}|~{3,})[ \t]*(\S*)[ \t]*$` with `^ {0,3}(\`{3,}|~{3,})(.*)$`; result was
      `Ran 202 tests … FAILED (failures=1)`, the single failure being this test
- [x] Full Python suite green after restore

**Notes:** This is the card that existed to close the narrow-guard class, and it is the one card
whose guard I could falsify directly. It held.

### IMPL-6 — Constrain the required-field checks to the frontmatter block ⚠️

**Status:** The production change is correct and the linter now behaves as intended. Its regression
test does not exercise the change: reverting the fix leaves the suite green.

**DoD checklist:**
- [x] A fixture note whose frontmatter omits a required field fails the linter, naming the field —
      `tests/fixtures/brain-memory/contract3-vault/AI/Sessions/2026-07-25-1600-claude-field-in-body.md`
- [x] A note with the field genuinely in frontmatter still passes — the sibling fixtures in the same
      vault
- [ ] **Reverting the change reddens the new negative test** — **NOT MET.** Restoring
      `grep -Eq "$pattern" "$note"` (whole-file) produced `Ran 202 tests … OK`
- [x] Existing doctor tests green; ShellCheck clean

**Root cause, measured.** The required pattern is anchored: `^outcome: (done|partial|abandoned)$`.
The fixture writes its body line as a list item — `- outcome: done — to nie powinno spowodować
PASSu w walidacji` (line 32) — which matches neither the old whole-file grep nor the new
frontmatter-scoped one. The note therefore fails for the trivial reason that the field is simply
absent, in both worlds. Rewriting line 32 to a column-0 `outcome: done` reproduces the intended
asymmetry exactly:

- whole-file grep (pre-fix): **matches** → the linter would PASS, which is the bug
- frontmatter-scoped grep (post-fix): no match → the linter FAILS, which is correct

**Verdict:** `partial`. The user-visible behaviour is right; the guard protecting it is not. This is
the third recorded instance of the class CLAUDE.md already names — a guard derived from a file that
happens to be correct rather than from the invariant. IV-01.

### IMPL-11 — Anchor the ruff exclusions to the repository root 🔀 ✅

**Status:** Implemented differently from the card's literal instruction, and correctly so.

**DoD checklist:**
- [~] `ruff format --check .` still reports 90 files — superseded. The card's bullet 1 contradicted
      its own bullet 2 (a previously-hidden file cannot become visible while the count stays fixed).
      The tree reports 99 files and passes
- [x] A Python fence dropped into the fixture `docs/` tree is now **seen** — probed:
      `tests/fixtures/skill-behaviour/lifecycle-chain/docs/zz_probe.py` → `1 file would be
      reformatted, 99 files already formatted`, then removed
- [x] `ruff check`, `mypy` green

**Notes:** The card prescribed `"/docs"`, which ruff matches against nothing — the immutable `docs/`
corpus would have entered the format gate (91 → 401 files). The executor measured three forms,
shipped `"./docs"`, and recorded the rule in CLAUDE.md's Gotchas. Better than the plan.

### IMPL-19 — Widen the executable inventory beyond `tools/` ✅

**Status:** Verified through the real gate, not through a unit fixture.

**DoD checklist:**
- [x] `npm run test:coverage` green with every `.js` under `design-prototype/` floored
- [x] A scratch `.js` dropped into `design-prototype/templates/` fails with `INVENTORY_UNFLOORED` —
      probed live: `INVENTORY_UNFLOORED: executable files on disk without a baseline floor:
      templates/zz-verify-probe.js`
- [x] `proto-tools.js` carries a floor
- [x] One named `INVENTORY_EXCLUSIONS` list, matched depth-agnostically; the walk still refuses to
      follow symlinks (`entry.isDirectory()` is false for a symlinked directory) and excludes
      `node_modules/`
- [x] CLAUDE.md's gotcha updated to the widened root and the `INVENTORY_ROOT` import rule

**Notes:** The integration-time catch recorded as Deviation 3 was real and load-bearing —
`run-node-coverage.js` recomputed the old root locally, so the guarantee held only by accident.
Both files now import the exported constant. This is the strongest card in the round.

### IMPL-24 — Every skill citing the version-display rule names its own target ✅

**DoD checklist:**
- [x] All 18 skills cite the reference exactly once and name a display target — swept live
- [x] The guard is red when any one citing line loses its target —
      `test_dropping_any_one_target_reddens_the_sweep` probes **every** skill in a `subTest` loop
      and asserts the defect set is exactly `{skill}`, so it also catches a probe that moves a
      second skill with it
- [x] The guard is derived from the citation — `skill_texts()` globs `*/SKILL.md`;
      `test_a_new_skill_citing_the_rule_without_a_target_reddens_the_sweep` builds a nineteenth
      skill in a temp tree
- [x] Payload budget and behaviour suite green
- [x] CLAUDE.md's target-less note replaced by the swept truth

**Notes:** `design-prototype` writes its target on the line below the citation. The guard windows to
the Markdown paragraph rather than the raw line, which is the correct reading of "a soft wrap counts
as one line", and the divergent shape is documented in the helper's own docstring. The impl report's
warning that a *third* shape is the signal to normalise is the right call — two is not yet a rule.

### IMPL-2 — Bound the git subprocess calls ✅

**DoD checklist:**
- [x] A stubbed slow git makes `check` exit non-zero with an error naming the timed-out subcommand
      — probed end-to-end through `main()`: `ERROR: git diff timed out (60s)`, exit 1
- [x] All existing git-backed tests pass unchanged
- [x] Full Python gates green

**Notes:** Two gaps sit beside the met DoD, both recorded as low findings rather than as a
downgrade, because the card's stated criterion is satisfied. The shipped test asserts only that some
error contains `"timed out"` — not the subcommand and not the exit code, both of which the card's
Test-scenarios line asks for (IV-03). And the timeout is invisible on a **bare** `check`: the
wedged call is `rev-parse` inside `_default_base`, whose `None` return is indistinguishable from
"not a Git work tree", so the run prints the benign skip warning and exits 0 (IV-02).

---

## Holistic audit

### Consistency across cards — ✅

- Four cards touched `pyproject.toml` across three rounds (IMPL-11, IMPL-12, IMPL-17) with no
  collision; the file is internally coherent (anchored excludes, exact pins, `strict = true`).
- Three cards touched `.github/workflows/tests.yml` (IMPL-13, IMPL-22); the result is one
  `concurrency` block plus `--branch`, with no job or permission drift.
- The four gate-block copies (workflow, CLAUDE.md, AGENTS.md, README.md) are identical and now
  machine-checked — previously an unguarded hand-propagated invariant.
- Shared mechanisms introduced this round each have exactly one home: `tests/support.py`
  (`load_guard`), `references/severity-mapping.md`, `INVENTORY_ROOT`, `TARGET_EXEMPTIONS`.
- The tier rule lives in three files by design (planner / adapter / executor) and a shipped sweep
  proves the `max()` wording exists in exactly one of them.

### Regressions — ✅

Full gate block re-run at `41eb391`, nothing skipped:

| Gate | Result |
|---|---|
| `coverage run --branch -m unittest discover` | 202 tests, OK |
| guard branch coverage (floor 82) | 84% |
| `tools/*` branch coverage (floor 47) | 95% |
| `finding_guard.py check --root . --base HEAD` | ok (85 findings, 82 cards, 35 open) |
| `tools/skill_payload_budget.py` | green; one `exempt-over-target`, no unexplained entry |
| `ruff format --check .` | 99 files already formatted |
| `ruff check .` | all checks passed |
| `mypy` (strict) | success, 3 source files |
| `shellcheck --severity=error` | clean |
| Node `npm run test` | 89 / 89 |
| Node `npm run test:coverage` | passed |
| Node `npm run format:check` / `lint` | clean, both now including `quality/*.js` |
| 18 `{skill}/references` symlinks (main tree) | intact |

No card downgrades a card an earlier committed report marked `verified`, so no downgrade-licensing
row is required by `_silent_downgrades`.

### Missed aspects — ⚠️

1. **Eight cards from this round are unverified.** `IMPL-28`..`IMPL-31` (`…-1441.md`), `IMPL-32`
   (`…-1449.md`), `IMPL-33`..`IMPL-35` (`…-1455.md`) were implemented in the same round and share
   one implementation report, but no verification covers them. `IMPL-33` in particular shipped the
   lifecycle's first closure outside an independent `verified` outcome — the highest-consequence
   change of the round — and `IMPL-35` used that mechanism immediately to close five findings. Both
   are currently self-attested. Recorded as IV-04.
2. **Rejected findings are properly closed.** `CR-27`, `CR-30`, `CR-35`, `CR-41`, `CR-43` are closed
   by `docs/audits/operator-decisions-20260803-1512.md` with attributed rows, not by silence. The
   set difference is exactly those five. Correct.
3. **The two measured description defects stay open by design.** IMPL-20 honestly recorded
   `impl-guide` scoring 0.0 and `ux-review` 0.155 against their own paraphrases, as `known_limit`
   with exact numbers. That preserves the measurement but mints no addressable identity, so nothing
   in the graph will bring them back. The impl report says as much. This is the *conformance vs.
   outcome* gap in miniature and is why the companion operator finding filed alongside this report
   exists; it is not a defect of this round's execution.

### Implementation cleanliness — ✅

- No `TODO`, `FIXME`, `HACK`, debug print, or commented-out code in any changed source file. The two
  pattern hits are legitimate: `mktemp`'s `XXXXXX` template and the coverage checker's intentional
  `console.log` report line.
- Deviations are documented rather than absorbed: eight entries, each with the measurement that
  forced it. Two of them (IMPL-11's non-working syntax, IMPL-22's false premise about its own proof)
  are cases where the card was wrong and the executor said so instead of complying.
- CLAUDE.md, AGENTS.md and README.md were updated in the same round, including retiring three
  gotchas that stopped being true and correcting the "waiver-free" claim that IMPL-26 invalidated.
- One cosmetic wart: `tests/test_finding_guard.py:1517` imports `os` inside a test method. No lint
  rule covers it and nothing depends on it; noted, not filed.

### Quality metrics — ✅

- Branch coverage `references/finding_guard.py` **84%** against the 82% floor; `tools/*` **95%**
  against 47%. Both floors are now branch-based, which is the substance of IMPL-22 — line coverage
  flatters a module that is almost entirely conditional.
- The `tools/*` floor at 47 against a measured 95 is a 48-point window. It was floored at the
  measured branch value when `tools/` held more code; `skill_payload_budget.py` is now the only
  module in scope and it is well covered. Not a defect, but the floor no longer ratchets anything.
- Node: 89 tests, `minimum_tests` 89 — zero slack, correctly ratcheted.
- No mutation tool is configured. Nine hand-built revert/mutant probes were run this session in its
  place; eight held and one (IMPL-6) failed.

### Security & performance of new code — ✅

- `_git` is now bounded at 60 s per call, per call rather than per run. The last unbounded external
  call in the toolkit is closed.
- `uninstall.sh`'s new removal branch is bounded three ways: the path must be a symlink, must be
  dangling, and its dead target's basename must equal the managed skill name. A foreign resolving
  link is untouched, with its own regression test.
- The widened inventory walk does not follow symlinks and excludes `node_modules/`, so widening the
  root did not reintroduce an unbounded traversal.
- `.claude/settings.json` lost a standing pre-approval for `git push` and gained nothing.
- No new inputs, endpoints, queries, or network calls exist in this round.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Vacuous guard | ⚠️ med. | IMPL-6 | `tests/fixtures/brain-memory/contract3-vault/AI/Sessions/2026-07-25-1600-claude-field-in-body.md:32` | The fixture's body line is `- outcome: done — to nie powinno spowodować PASSu w walidacji`, a list item. The required pattern is anchored (`^outcome: (done\|partial\|abandoned)$`), so that line matches neither the pre-fix whole-file grep nor the post-fix frontmatter-scoped one: the note fails only because the field is genuinely absent. Measured — restoring `grep -Eq "$pattern" "$note"` leaves the suite at `Ran 202 tests … OK`. IMPL-6's DoD bullet 3 is not met and the frontmatter-boundary rule is unprotected. | Rewrite line 32 to a column-0 `outcome: done` so the body line actually matches the pattern; confirm the asymmetry by reverting `doctor.sh`'s two `frontmatter_block \| grep` calls and watching only this test redden. While there, add the positive half explicitly (a note with the field in frontmatter passes) so both directions are pinned rather than inherited from sibling fixtures. |
| IV-02 | Silent skip | 💡 low | IMPL-2 | `references/finding_guard.py:585-598` (`_default_base`), `:641-643` (`main`) | A bare `finding_guard.py check` with a wedged git exits **0**. `_default_base` calls `rev-parse` first; on `TimeoutExpired` `_git` returns a string, `_default_base` cannot distinguish that from "not a Git work tree", returns `None`, and `main` prints `warning: no Git HEAD to compare with; the immutability and Handoff guards were skipped` and passes. Probed: `check` with all git calls wedged → `ok (1 findings, 0 cards, 1 open)`, exit 0. Same file's `--root` validation exists precisely to stop a broken gate reading as a clean one. The documented gate command passes `--base HEAD` and does fail correctly, which is why this is low. | Make `_default_base` distinguish a timeout from a missing work tree — return a sentinel (or propagate the error string) so `main` reports `ERROR: git rev-parse timed out (60s)` and exits 1 instead of warning. The warning path should remain reserved for "there is genuinely no HEAD". |
| IV-03 | Test under-assertion | 💡 low | IMPL-2 | `tests/test_finding_guard.py:1548-1575` | `test_handles_git_subprocess_timeout` asserts only `any("timed out" in error …)` against `guard_changes`. The card's Test-scenarios line asks for "message and exit code", and the DoD names the subcommand. Neither is asserted, so the message could lose the subcommand name — the whole point of routing the timeout through the error channel — with the test still green. | Assert the exact substring `git diff timed out` and drive the case through the CLI (`run_guard(root, "check", "--base", "HEAD")` under the patch) so the exit code is part of the contract. Fixing IV-02 in the same change lets one test cover both invocation shapes. |
| IV-04 | Unverified scope | 💡 low | holistic | `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#{IMPL-28,IMPL-29,IMPL-30,IMPL-31}`, `…-1449.md#IMPL-32`, `…-1455.md#{IMPL-33,IMPL-34,IMPL-35}` | Eight cards implemented in this same round, under one implementation report, have no verification. `IMPL-33` added `## Finding decisions` — the lifecycle's first closure outside an independent `verified` outcome — and `IMPL-35` used it the same day to close five findings. A closure mechanism whose own card is self-attested is the one place where independent verification matters most. | Run `/impl-verify` on each of the three addendum guides in a fresh session, `…-1455.md` first. Verifying `IMPL-33` before `IMPL-34`/`IMPL-35` keeps the mechanism's proof ahead of its first use. |

## Recommendation

⚠️ **Requires fixes** — 4 findings, one of them a false guard that must be closed before the round
is treated as protected. Everything else in the 27-card scope holds under adversarial probing:
gates green, floors ratcheted, deviations recorded rather than absorbed, and eight of nine
regression guards proven non-vacuous by revert or mutant.

Run `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md`
to turn these into cards. IV-01 through IV-03 are one small workstream on two files
(`tests/fixtures/brain-memory/…`, `references/finding_guard.py`, `tests/test_finding_guard.py`);
IV-04 is not a code change but three verification runs.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- **ADD** (Gotchas): a regression guard whose fixture is *shaped* like the failure but does not
  actually match the checked pattern is the same vacuous-guard class as a too-narrow sweep. The
  anchored-pattern case is now the measured third instance: an anchored regex (`^…$`) makes a
  Markdown list item, an indented line, or a backticked mention a non-match, so a fixture must be
  checked against the pattern rather than eyeballed. The only reliable test is the revert probe.

### Pattern Clarifications

- **Quality gates**: the recorded `TARGET_EXEMPTIONS` entry is measured at 39,579 B. CLAUDE.md and
  the tool agree today. Worth one line noting that `vault-review` sits 21 B under target, so the
  next editorial touch there needs a reviewed exemption or a shrink — currently only the
  implementation report's Warnings carry that.

### New Patterns to Document

Nothing missing — `tests/support.py`, `references/severity-mapping.md`, `TARGET_EXEMPTIONS` and the
widened `INVENTORY_ROOT` are all already described in CLAUDE.md.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md`

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-impl-report-20260803-1531.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24,IMPL-25,IMPL-26,IMPL-27}`, IV-01, IV-02, IV-03, IV-04
- State: `partial`
- Evidence: `41eb391; 202/202 Python + 89/89 Node; branch floors 84%/95% against 82/47; finding_guard check --root . --base HEAD ok (85 findings, 82 cards, 35 open); 9 independent revert/mutant probes, 8 held and IMPL-6's failed`
- Next: `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md`
