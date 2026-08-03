# Implementation Report — v10 medium closure

## Summary
- **Source guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md`
- **Source report:** `docs/audits/code-review-report-v10.md`
- **Result commits:** `29e2561` (round 1, 17 cards), `18991b2` (operator tier recalibration),
  `620285f` (round 2, 3 cards + integration budget re-record), `c1de7bc` (version bump 5.6.0,
  tagged `v5.6.0`)
- **Toolkit version:** 5.6.0
- **Runtime and workspace mode:** Claude Code (Agent API with parallel sub-agents), **shared
  working directory**. Worktree isolation is nominally available but unusable for this repository:
  pre-flight found `core.symlinks=false` in the repo config, so any worktree materializes the 18
  `{skill}/references` symlinks as text files (the recorded CLAUDE.md gotcha). Per the
  never-fake-isolation rule the round ran shared-directory with disjoint per-agent file ownership;
  agents did not commit; the orchestrator integrated serially and made every commit.
- **Reasoning tier applied:** the Agent API exposes a model selector but **no per-agent effort
  selector**, so each combination collapsed to its model and effort degraded to the session
  setting (recorded per the adapter rule). Round 1 (pre-recalibration table, first-listed):
  A `economy→high` → Fable 5; B `standard` → Sonnet 5; C `high` → Fable 5; D `standard` →
  Sonnet 5; E `economy→high` → Fable 5; F `economy` → Haiku 4.5. Mid-execution the operator
  reviewed the calibration and recalibrated `high` to Opus 5-first with named Fable escalation
  (commit `18991b2`); Round 2 resolved against the new table: G `standard` → Sonnet 5;
  H `high` → Opus 5; I `high` → Opus 5 (no card had a named Fable escalation reason).
- **Agent bases:** all six Round-1 agents reported `da1ef69`; all three Round-2 agents reported
  `18991b2`. No mismatches; the HEAD precondition triggered no stops.
- **Baseline tests:** 112 Python + 69 Node (all green at `da1ef69`)
- **Final tests:** 150 Python + 83 Node (+38 Python, +14 Node)
- **Branch coverage (changed files):** Python is line coverage by design of IMPL-15:
  `references/finding_guard.py` 85% floor, `tools/` 54% floor, both enforced in CI. Node ratchet
  green with the new full-inventory rule; all 16 report files floored at measured values
  (refresh.js entered the report at 45.63% lines from previously invisible).
- **Mutation score (changed files):** N/A as tooling (excluded by triage decision in the guide);
  per-card scratch mutants stood in — every recorded revert-check reddened exactly its own tests
  (rename/typechange filter, `is_symlink` branch, root guard, classifier body, cluster ranges,
  routing sweep, marker-merge logic A/B/C, dangling-link rule, render `join`, donor drift, zstd
  seam).
- **Total cards:** 21 | ✅ 21 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — the guide's grouping held; no cross-card root-cause
  merge was needed.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-1` | implemented | `29e2561`; probe both directions (scratch fence red pre-exclude, green post), `ruff format --check .` clean, scratch removed |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-2` | implemented | `29e2561`; greps resolve only to historical docs/, Node 81/81 and Python suites green post-deletion |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-3` | implemented | `29e2561`; 18/18 skills cite version-display.md exactly once, off-by-one wording gone, open-threads wired with snapshot-header target |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-4` | implemented | `620285f`; AGENTS.md semver grep exit 1, gate lists match tests.yml (commands executed as evidence), `tests/test_version_consistency.py` red-on-drift scratch-verified |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-5` | implemented | `29e2561`; no "18-23" outside docs/, tiling test red under both scratch drift directions, N derived from review-areas.md headings |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-6` | implemented | `29e2561`; `AMDRT` + `_discover` symlink rejection, two-sided revert-checks (49/50 then 48/50 in scratch), live corpus derivation unchanged |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-7` | implemented | `29e2561`; nonexistent/file root → ERROR exit 1 for check and open (4 tests), empty-dir warn+0 pinned |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-8` | implemented | `29e2561`; boundary stated in both files with the same escalation trigger, FINDING_TOKEN untouched, zero live HAND rows grep-proven |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-9` | implemented | `29e2561`; emphasis-stripping classifier, latest-changes 20,828→34,537 B, figures re-recorded once post-C (and once more at round-2 integration by the orchestrator), docstring states both error directions |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-10` | implemented | `29e2561` (procedures) + orchestrator-executed tag ops: `v5.5.1` at dd44bf4, 59 `impl-save/*` deleted with per-tag classification evidence (17 ancestors, 42 superseded), sweep line in runtime-execution.md; `v5.6.0` created by the new procedure at `c1de7bc` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-11` | implemented | `29e2561`; citations in vault-review PREPARATION, brain-memory RECALL, open-threads conditional; classifier confirms mandatory/conditional intent |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-12` | implemented | `29e2561`; three inbound profile refs, goal-loop template idiomatic (0 "findings" tokens in the fenced block), literals verbatim |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-13` | implemented | `29e2561`; six Polish descriptions, 6 Polish briefs across all families, all-skills sweep red-on-old (0.550 brain-memory reproduced) / green-on-new (max 0.428) |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-14` | implemented | `29e2561`; disk-derived inventory, `INVENTORY_UNFLOORED` + ambiguity guard wired into both entry points, entry-removal and scratch-file revert-checks recorded, refresh.js visible and floored |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-15` | implemented | `29e2561`; coverage-wrapped unittest in tests.yml + two floor steps (85%/54% at measured values), three failure-shape scratch-verifies, YAML validated, local dry-run green |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-16` | implemented | `29e2561`; explicit `if…fi`, claude-only apply exit 0 (red pre-fix: exactly 3 tests), codex path and dry-run pinned |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-17` | implemented | `29e2561`; 12 contract tests over 4 fixture-home scenarios, mutation-catch evidence A/B/C (marker merge, hook-path guard, jq merge), ~1.4 s runtime |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-18` | implemented | `29e2561`; dangling-first replacement rule, moved-repo physical-rename test red pre-fix, foreign valid link refusal pinned |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-19` | implemented | `29e2561`; `path.resolve` target, relative-dir seam test red under old `join` (recorded), 3 new tests |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-20` | implemented | `620285f`; donor route succeeded — 417 B synthetic schema-only donor as base64 text, generate-fig→decode/inspect round-trip with exact nodeChange/type/text/color assertions, drift and zstd guards adversarially verified, manual Figma import documented as acceptance step |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-21` | implemented | `620285f`; lib.sh sourced by all three scripts, evidence-utils.js required by both duplicating checkers, 60-invocation doctor probe byte-identical (sha `ebca0636…` pre = post), each helper defined exactly once, partial-delete guard tested |

Fix levels: IMPL-3/5/10/21 are shared-mechanism fixes (3+ occurrences → single home); the rest are
inline fixes per their cards; 2-occurrence observations that did NOT trigger extraction are listed
under Warnings.

## Architectural changes
- **Single homes created:** `brain-memory/setup/lib.sh` (endpoint constants, config predicates,
  XDG resolution, jq handler filters, codex-binary detection; sourced by setup/doctor/uninstall),
  `design-prototype/tools/quality/evidence-utils.js` (digest/path helpers for the two duplicating
  checkers), canonical cluster split in `references/review-areas.md`, version-display citations
  with per-skill targets (12 paraphrases deleted).
- **New standing gates:** Python coverage floors in CI (finding_guard 85%, tools/ 54%),
  full-inventory Node ratchet (`INVENTORY_UNFLOORED` on any unfloored non-test `.js`),
  `tests/test_version_consistency.py` (version trio agreement + AGENTS.md semver absence),
  executable fig-export round-trip via the committed synthetic donor.
- **Guard surface:** immutability filter covers typechanges (`AMDRT`), discovery rejects
  symlinked artifacts, `--root` fails fast; HAND-nn explicitly documented outside the no-loss
  guarantee with an escalation trigger.
- **Calibration:** `high` tier is Opus 5-first; Fable 5 needs a named, recorded escalation reason;
  a model-only runtime collapses combinations to the cheaper first-listed model (operator decision,
  `18991b2`).

## Warnings
- `npm run lint`/`format:check` globs exclude `quality/*.js` entirely (flagged independently by
  Workstreams A and I; verified manually with npx this round) — strong candidate for a card in the
  next batch.
- `minimum_tests` stays at 52 in the Node baseline: ratcheting it requires editing
  `test/quality/executable-quality.test.js`, which hardcodes the transcript count — future-card
  candidate (Workstream A).
- `design-prototype/templates/proto-tools.js` remains outside both the coverage report and the
  disk-inventory rule (scoped to `tools/`); one remaining instance of the invisible-file class
  (Workstream A).
- The unanchored ruff `extend-exclude = ["docs", …]` also matches
  `tests/fixtures/skill-behaviour/lifecycle-chain/docs/` — zero effect today; anchor to `/docs`
  if that fixture tree ever gains a Python fence (Workstream B).
- Python coverage is line-based per the card's literal command; a `--branch` variant measured
  83%/47% — a one-flag follow-up if branch floors are wanted (Workstream B).
- `uninstall.sh` still cannot clean foreign-prefixed stale links (outside IMPL-18's scope;
  Workstream E).
- Four of the wired-five skills cite `version-display.md` without naming a display target on the
  citing line, which the reference itself requires — low-severity follow-up (Workstream C).
- `impl-verify`'s description carries a pre-existing duplicate English trigger
  ("check implementation" twice) (Workstream C).
- 2-occurrence duplication left in place by design: `die`/`note`/`plan`/`temp_near`/`backup_once`
  between setup.sh and uninstall.sh; the two `requireObject` wrappers (different error taxonomies);
  `MCP_REMOTE_SCRIPT` moved verbatim though dead (Workstream I).
- The Node coverage-table parser stores directory rows as 0% entries (`Number('') === 0`), so its
  "measured files" count overstates — harmless to the ratchet, pinned by an untouchable fixture
  test (Workstream A).
- `design-prototype/SKILL.md` is 39.6 kB — over the 30 kB target it already exceeded (deliberate
  boundary), now including the manual-acceptance bullets; `vault-review/SKILL.md` sits 21 B under
  target — the next editor must move detail off the mandatory path.

## CLAUDE.md Changes Made
- Quality-gates block rewritten to match `tests.yml` exactly (coverage-wrapped unittest, two floor
  reports, ShellCheck, npm-audit pair, `format:check`/`lint`) — IMPL-4.
- Gotchas: moved-repo entry sharpened to the now-true behavior (dangling links replaced, foreign
  resolving links refused); worktree gotcha now names the operational consequence (implementation
  rounds run shared-directory here); two new entries — the `INVENTORY_UNFLOORED` baseline rule and
  the lint/format blindness of `quality/*.js`.
- Current state: version `5.6.0`.

## Deviations from plan
- **Workspace mode:** the guide's execution plan resolved at run time to shared working directory
  (adapter's own rule) because `core.symlinks=false` makes worktrees unfaithful for this repo —
  recorded above; no agent was told it was isolated.
- **Tier resolution changed mid-execution by operator decision:** Round 2's two `high` cards ran
  on Opus 5 under the recalibrated table instead of pre-recalibration Fable 5. The recalibration
  itself (`18991b2`) is an operator-decided change outside the guide's card scope, taken the short
  route deliberately (diagnosis proven in-session; realized in the adapter, its single home) and
  recorded here and in the CHANGELOG.
- **IMPL-10 tag operations** were executed by the orchestrator from Agent C's prepared commands
  (shared-directory rule: agents mutate no refs); evidence lists in the session scratchpad and
  classification summary in the card row above.
- **IMPL-9 figures were re-recorded twice:** once by Workstream C (its card's single re-record
  after C's own edits) and once by the orchestrator at round-2 integration (delivery +734 B from
  the recalibration, design +850 B from IMPL-20's SKILL.md bullets) — the fixture's own
  measured-at marker documents both.
- **Workstream C:** brain-memory description "across the whole vault" → "across the entire vault"
  (outside IMPL-13's named six, inside C's ownership) — empirically required to clear the new
  all-skills sweep; meaning-preserving, red→green verified.
- **Workstream I:** touched `quality/run-node-coverage.js` (inside the guide's workstream
  ownership, outside the orchestrator's narrower launch list) because it holds one of the two
  duplicated helper copies — the card's "two Node quality scripts" premise was off by one file and
  the code was trusted over the card; three baseline floors re-recorded fractionally lower on
  denominator redistribution with lcov-absolute proof that no coverage was lost; `$0` →
  `${BASH_SOURCE[0]}` in setup.sh for one sourcing idiom; CR-29's unquoted `$bin` deliberately NOT
  fixed (out-of-guide finding left open).
- **Workstream G:** local npm-audit gate documented as a portable two-liner instead of CI's
  artifact-upload plumbing (verified against the checker's CLI parser); npm gate lists reformatted
  one-command-per-line to avoid an `&&`/`|| true` precedence hazard; the version test is ~113
  lines, not the card's "~10 lines" hint, to cover the card's own non-vacuity scenarios.
- **Workstream B:** `coverage` pinned in the repo's existing range style — CR-45's exact-pin
  question (open low) left untouched.

## Failed / skipped cards
None.

## Suggested Memory Updates
- Model-tier economics: Mateusz challenged the Fable-first `high` calibration on cost
  ($10/$50 vs Opus $5/$25) and chose Opus-first with named escalation. When resolving reasoning
  tiers or proposing model defaults, prefer the cost-effective option and reserve the frontier
  model for named, recorded reasons — this generalizes his existing question-defaults and
  cost/benefit-filter feedback to model selection.

## Follow-up
- Run `/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md` in a
  fresh context to check DoD compliance independently.
- The 21 open lows (CR-25..CR-45, IV-01) plus this round's Warnings are the natural input for the
  next planning batch.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21}`
- State: `implemented`
- Evidence: `29e2561 + 620285f (rounds), 18991b2 (recalibration), c1de7bc (bump, tagged v5.6.0); 150/150 Python, 83/83 Node, coverage floors 85%/54% enforced in CI, full-inventory ratchet green, finding_guard check ok (68 findings, 47 cards, 43 open), payload budget ok, ruff format/check, mypy, ShellCheck, Prettier, ESLint all clean`
- Next: `/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md`
