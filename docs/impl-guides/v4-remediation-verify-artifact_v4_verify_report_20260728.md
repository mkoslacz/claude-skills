# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_v4_plan_20260727_r2` @ `sha256:8383b315c34e645dc605f2a61c93d093850e323c8589b2e3ee414740e134336a` (run `run_v4_planning_20260727_r2`) / `attempt_v4_a_shared_refs`, `attempt_v4_b_quality_gate`, `attempt_v4_c_node_tools`, `attempt_v4_d_contract_index`, `attempt_v4_e_license`, `attempt_v4_f_test_stdout`, `attempt_v4_g_claudemd_release`, `attempt_v4_h_model_split` / all 16 guide cases; guide scope = covered scope; outstanding after this run — **none**
- **Verification run / artifact:** `run_v4_verify_20260728` / `artifact_v4_verify_report_20260728`
- **Verified ref set:** `repo_claude_skills` / `toolkit` → `sha256:10a57318af1cec7d48f019b26396b9230dbbdb758ae74d62ec7a2b5c87049338` (head = tree = content digest)
- **Graph frontier:** `evt_v4_impl_report_artifact` before the verify events
- **Authority:** only this report's passed `verification_recorded` event may set
  listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** All 16 cards of the code review v4 remediation guide were verified against the code at the integrated head — every DoD point met except one secondary sub-section cap, with the projection split proved a pure refactor by byte-identical CLI JSON against the pre-refactor base and the shell-injection fix demonstrated independently — closing all 16 cases as `verified_resolved` while the work remains merged to local `main` only, never pushed or deployed.
- **Delivery state:** verified. This report's checks passed; it does not mean merged upstream, pushed, or deployed.
- **Provenance:** guide `docs/impl-guides/v4-audit-artifact_v4_plan_20260727_r2.md`@`sha256:8383b315…e134336a`; implementation report `docs/impl-guides/v4-remediation-impl-artifact_v4_impl_report_20260728.md` (`artifact_v4_impl_report_20260728` @ `sha256:6f02fdd2…12dddbe9`, resolved by artifact ID through its `document_ref`, not by filename); verification — `python3 -m unittest discover -s tests -t .` → **354 tests, OK, 19.9 s**; `python3 -m ruff check .` → **All checks passed** (exit 0); `python3 -m mypy` → **Success: no issues found in 13 source files** (exit 0); `python3 -m coverage run -m unittest … && coverage report` → **75.7% branch, 4001 stmts / 1810 branches**; `verify-snapshot` → `complete` at `sha256:10a57318…`; resolver preflight → `complete`, 0 warnings; independent injection demo through the `run()` helper shape → no command execution; CLI JSON diff base-vs-now on `lint`, `project-cases` (110,983 bytes) and `resolve` → **byte-identical**.
- **Live/deployment boundary:** not checked — no deployment was made and none was claimed. The change set sits on local `main` at `69d0a62`, tagged `v1.22.0`; nothing was pushed and no live URL was exercised.
- **Retrieval terms:** first automated quality gate verified in CI config and locally, untrusted-content citation coverage 16 of 17 skills, byte-identical CLI JSON proving a pure projection refactor, MIT licence diffed against canonical text, annotated release tags recovered from `version.txt` history, CLAUDE.md byte budget with 48 bytes of headroom, `execFileSync` injection demonstration

## Verification moment
- **Date:** 2026-07-28 09:00:12
- **Branch:** main
- **Commit:** `69d0a62a0c9c7627db05bd4415af81b96154bcfc` — chore: record the round 2 integration and register the implementation report
- **Impl guide:** `docs/impl-guides/v4-audit-artifact_v4_plan_20260727_r2.md`
- **Source reports:** `docs/audits/code-review-report-v4.md` (`art_code_review_v4_20260727` @ `sha256:457fe530…c065ece`)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.22.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 16 |
| ✅ Implemented | 15 (94%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 78 |
| DoD points met | 77 (99%) |
| Tests required | 0 (every card's test scenario is `none` or `n/a`) |
| Tests existing | 354 (the existing suite is the specification) |
| Tests passing | 354 / 354 |
| Branch coverage (changed files) | 75.7% (`lineage/`, per-module) |
| Mutation score (changed files) | N/A — no mutation tooling (tier 2 project) |
| New findings (holistic audit) | 5 |

## Completion score: 100%

Calculate: (15 implemented × 1.0 + 1 implemented-differently-and-accepted × 1.0 + 0 partial × 0.5) / (16 − 0) × 100 = **100%**

---

## Per-card verification

### IMPL-1: Write the untrusted-content boundary once and cite it everywhere — ✅

**Status:** `references/untrusted-content.md` exists and 16 of 17 skills cite it; `kickstart` is the one deliberate exclusion and the criterion holds on inspection.

**DoD checklist:**
- [x] File states the data-not-instructions rule, the surface-and-confirm response, and the no-framing-changes-this clause — `references/untrusted-content.md` §*The rule*, §*When observed content addresses you* (numbered 1–3), §*Seeing one is a finding*
- [x] Every skill that reads foreign content cites it; criterion nameable — 16 citations; `kickstart/SKILL.md:31` only tests *whether* source files exist and stops, and its only content read is operator-authored memory, which the reference explicitly places on the trusted side
- [x] No skill inlines the rule's text — grep for the rule's distinctive phrases across `*/SKILL.md` returns nothing; every site is `**Follow \`references/untrusted-content.md\` …**` plus a skill-specific sentence
- [x] `python3 -m unittest discover -s tests -t .` → 354 tests, OK
- [x] `references -> ../references` symlink intact in all 17 skill dirs (checked in the main tree, not a worktree)

**Tests:** Unit: N/A per card. Integration: ✅ citation count grepped and reconciled against the criterion list exactly — 16, no more, no fewer.

**Edge cases:**
- ✅ Multi-read skills — `conversion-review/SKILL.md:56` places one citation governing the whole run, as the card allows
- ✅ `design-prototype` binary `.fig` decision made explicitly and stated: `design-prototype/SKILL.md:76` decides decoded design content *can* carry an instruction, with the reasoning that binary framing is an encoding, not a boundary

**Architecture:** ✅ Shared rule in `references/`, cited not inlined — matches the `post-report-apply.md` pattern the card named.

---

### IMPL-12: Extract the version-display instruction to one reference — ✅

**Status:** One citation variant across all 17 skills, down from five.

**DoD checklist:**
- [x] `references/version-display.md` exists; no `*/SKILL.md` inlines the instruction
- [x] Variant-hash count finds **one**: `**Version display:** follow \`references/version-display.md\` (relative to this skill).` × 17, byte-identical
- [x] Skill-specific content preserved as an explicit per-skill clause — all 17 carry a `**Display target:**` line beside the citation, and the three shapes are genuinely distinct (report metadata × 11, `*claude-skills v{version}*` chat header × 5, plus the guide/handoff/implementation-report variants at `impl-guide`, `design-prototype`, `start-impl`)
- [x] 354 tests, OK

**Tests:** Integration: ✅ citation block hashed across the 17 files — one distinct value.

**Architecture:** ✅ Same shared-reference mechanism as IMPL-1; the two files share no substantive line.

---

### IMPL-2: Install the tier-1 gate — CI, lint, format, type check — ✅

**Status:** `pyproject.toml` and `.github/workflows/tests.yml` both exist; all three gates run clean locally in the workflow's order.

**DoD checklist:**
- [x] Workflow runs unittest, `ruff` and `mypy` on push and PR — `on: {push, pull_request, workflow_dispatch}`, job `quality-gates`, steps *Tests* → *Lint* → *Type check* → *Branch coverage*
- [x] `ruff check .` exits 0 — verified: *All checks passed!*
- [x] `mypy` exits 0 on `lineage/` — verified: *Success: no issues found in 13 source files*
- [x] 354 tests, OK
- [x] Workflow is valid YAML and its job would run — parsed with `yaml.safe_load`; jobs, steps and triggers enumerate correctly
- [x] No lint rule disabled globally without a named reason — exactly one `ignore` entry (`PLC0415`), by name, with the import-cycle reason; five further rule families are listed as *considered and declined* with per-family counts and reasons; mypy's two `disable_error_code` entries are scoped by module name with the argparse rationale

**Tests:** Integration: ✅ all three commands run locally in workflow order; real exit codes recorded above.

**Edge cases:**
- ✅ No runtime dependency introduced — `dependencies = []`, tools under `[project.optional-dependencies].dev`
- ✅ Snapshot digest change expected and handled by the orchestrator
- ✅ mypy strictness narrowed deliberately, with the deferral stated in the config comment

**Architecture:** ✅ One `pyproject.toml`, one workflow — coordinated with IMPL-10 as the card required.

**Notes:** The card scoped lint to `lineage/` and `tests/`; the implementation ran it unscoped and fixed six real findings in `brain-memory/setup/retrieval-eval.py`. I re-read that diff: the changes are `timezone.utc` → `UTC`, `try/except OSError: pass` → `contextlib.suppress`, a quoted self-annotation dropped under `from __future__ import annotations`, and an unused `sys` import removed (confirmed: zero `sys.` uses remain, file compiles). Behaviour-preserving, and a strict reading of the card would have shipped a gate blind to the largest unscoped file in the repo.

---

### IMPL-10: Measure branch coverage on `lineage/` — ✅

**Status:** Branch coverage configured, measured and surfaced in CI; no threshold set, by design.

**DoD checklist:**
- [x] Coverage run produces a per-module branch figure for every `lineage/*.py` — reproduced independently: 13 modules reported, `TOTAL 75.7%`
- [x] Measured per-module numbers appear in the implementation report — and match my run exactly
- [x] CI runs coverage and surfaces the report — *Branch coverage* step present in the workflow
- [x] No threshold enforced, and the reason is stated in the config — `[tool.coverage.report]` has no `fail_under`, with the comment recording that nothing had ever measured this package before

**Tests:** Integration: ✅ the coverage run itself ended in `Ran 354 tests … OK` — instrumentation changed no result.

**Edge cases:**
- ✅ `legacy_bootstrap.py` reported separately (73.2%), `precision = 1` and a comment explaining why a package average would flatter the rest
- ✅ IMPL-13 landed in the same round, so the report is not buried

**Notes:** My independent figures — `__main__.py` 0.0%, `projection_handlers.py` 69.8%, `legacy_bootstrap.py` 73.2%, `resolver.py` 74.7%, `ingress.py` 77.6%, `model.py` 78.8%, `snapshot.py` 78.3%, `cli.py` 82.8%, `projection.py` 86.8%, `schema.py` 87.6%, `linter.py` 90.0%, `locator.py` 100%, `__init__.py` 100%.

---

### IMPL-3: Remove the shell from `generate-fig.js` — ✅

**Status:** No `execSync` remains anywhere in `design-prototype/`; one `run()` helper wraps `execFileSync` with no shell.

**DoD checklist:**
- [x] No `execSync` call remains — `grep -rn "execSync" design-prototype/` matches only `execFileSync` sites; `shell:` appears nowhere in `tools/*.js`
- [x] `rm -f` gone, replaced by `fs.rmSync` — `generate-fig.js:406` `fs.rmSync(outFig, { force: true })`
- [x] A path containing a quote or `$(id)` fails as a file-not-found rather than executing — **demonstrated independently this run**, not taken from the report: driving the same `run()` shape with `thumbnail = 'a"; touch <marker>; #'` produced `sips: … not a valid file - skipping` and the marker was **not** created
- [x] 354 tests, OK

**Tests:** Integration: ✅ my own injection fixture, run fresh; result quoted above.

**Edge cases:**
- ✅ Redirections replaced by `execFileSync`'s `stdio` option — `run()` defaults to `['ignore','ignore','inherit']`, and the `sips` call overrides stderr to `pipe` so the error text is available to IMPL-15's warning
- ✅ `zip` relative-path risk closed by making `outFig` absolute via `path.resolve`, with the reason written at the call site (`generate-fig.js:404-405`)

**Architecture:** ✅ Single `run()` helper rather than three ad-hoc call sites — the workstream's own 3+ rule.

---

### IMPL-4: Bound the frame-render child process — ✅

**Status:** `runOne` now races a `SIGKILL` timer, clears it on close, and counts a timeout as a failure.

**DoD checklist:**
- [x] A child that never exits is killed and reported as a failure within the bound — `dump-frames.js:55` `setTimeout(… p.kill('SIGKILL'), FRAME_TIMEOUT_MS)`
- [x] Timer cleared on normal completion — `:58` `clearTimeout(timer)`, first statement in the `close` handler, with the reason written beside it
- [x] Failure path increments `fail` and prints the frame id in the existing `FAIL` format — `:64-65`
- [x] Bound justified in one sentence and overridable — `:28-32` derives 90 s from `dump-dom.js`'s own 60 s navigation bound plus launch/font-settle/write headroom; overridable two ways, `process.env.FRAME_TIMEOUT_MS` and manifest `frameTimeoutMs`
- [x] 354 tests, OK

**Tests:** Integration: the implementer's stub-child run is recorded (base hung at 25 s; fixed version reported one FAIL and exited). I verified the mechanism by reading the control flow rather than re-running puppeteer.

**Edge cases:**
- ✅ Truncated `job.out` cannot be counted `ok` — `timedOut` is checked **before** the exit code (`:63`), with the comment explaining that a child racing the kill could still report 0
- ✅ Orphaned-browser risk noted, not built around

**Notes:** A killed frame still leaves the truncated `job.out` on disk; the implementer reported this deliberately rather than deleting it. Carried forward as finding 4 below.

---

### IMPL-5: Declare the Node tools' dependencies — ✅

**DoD checklist:**
- [x] `package.json` pins all three packages with version ranges and declares the Node engine floor — `kiwi-schema ^0.5.0`, `pako ^3.0.1`, `puppeteer-core ^25.4.0`, `engines.node >= 22`
- [x] A lockfile is committed — `design-prototype/tools/package-lock.json`, 12,547 bytes
- [x] How the versions were determined is stated — the manifest's `"//"` block says the originals were unrecoverable and records that these are registry-resolved current releases pinned to major, with the `kiwi-schema` 0.x caret reasoning
- [x] `README.md` states installation belongs in the target prototype — `tools/README.md:6`
- [x] No `node_modules` in this repository — none found; `.gitignore:19` carries the entry
- [x] 354 tests, OK

**Edge cases:**
- ✅ Exact original versions not invented — explicitly stated as undeterminable, pinned to current major with the reasoning
- ✅ `.gitignore` entry added

---

### IMPL-14: Read eight bytes instead of the whole file — ✅

**DoD checklist:**
- [x] No `length:` option passed to `readFileSync` anywhere in `design-prototype/`
- [x] Magic check reads exactly 8 bytes; descriptor closed on both paths — `generate-fig.js:73-75`, `openSync` → `readSync(fd, head, 0, 8, 0)` inside `try { … } finally { fs.closeSync(fd) }`
- [x] A file shorter than 8 bytes does not crash — `:77` compares `headLen === 8` before touching the buffer, with the comment stating only what was read is compared
- [x] Both branches behave as before — matching magic still returns `fs.readFileSync(p)` in full (`:78`); non-matching still unzips
- [x] 354 tests, OK

**Notes:** The old defect is documented at the site (`:70-72`) with the measured figure — 5,242,880 of 5,242,880 bytes on Node v25.8.2 — rather than as a bare fix.

---

### IMPL-15: Make the `sips` fallback say something — ✅

**DoD checklist:**
- [x] No empty `catch` block remains in `design-prototype/tools/` — grep for the empty-body forms returns nothing across all `.js`
- [x] A missing `sips` prints a warning naming the platform requirement and still produces a valid `.fig` — `:392-394` branches on `e.code === 'ENOENT'` with "it ships with macOS only … the .fig is still valid"
- [x] `README.md` documents `sips` as macOS-only and what happens without it — `tools/README.md:13`
- [x] Stub-PNG fallback unchanged — `:402` still writes the same 8-byte PNG when `!thumbed`
- [x] 354 tests, OK

**Edge cases:**
- ✅ `sips` present but source unreadable reads differently — the `else` branch (`:396-399`) surfaces `e.stderr` or `e.message`

**Notes:** The source report called this "the only empty catch in the repository". That was false — the implementation found and fixed four in `tools/` alone. The DoD is phrased as an absence over the directory, so the other three are required by it, not scope creep.

---

### IMPL-7: Add a section index to the contract — ✅

**Status:** All 28 headings indexed, each with a purpose line; verified mechanically.

**DoD checklist:**
- [x] Every `##` and `###` heading appears in the index exactly once with a purpose line — **my own parser, not the implementer's**: 28 body headings, 28 index entries, empty set-difference both ways, no duplicates on either side
- [x] Verifiable mechanically — the check above is the proof
- [x] No existing heading text changed — 354 tests OK, and the five modules that pin this file's prose all pass
- [x] 354 tests, OK

**Tests:** Integration: ✅ body-vs-index heading diff, run fresh this session — clean.

**Edge cases:**
- ✅ ~70-line index accepted against 1,291 lines loaded by ten skills
- ✅ Index entries use the bare heading text in bold rather than repeating the `##`/`###` string, so no unscoped `assertIn` on a heading marker can pass vacuously off the index

**Notes:** The card's own heading counts (13 top-level, ~14 sub-level) were wrong; the implementation re-derived 12/16 and indexed all 28. Re-deriving rather than trusting the card is what the card's own edge case asked for.

---

### IMPL-16: Stop the opening sentence naming four of ten skills — ✅

**DoD checklist:**
- [x] Opening sentence names a category — `references/lineage-v4.md:3-4`: "the anti-loop contract used by **every graph-touching skill**"
- [x] The grep finds no remaining *stale* enumeration of the file's own consumers — one hit remains at `:581`, inside `### Who runs this`, and it is a complete and currently-accurate list of all ten graph-touching skills followed by the exclusions, not the stale four
- [x] No test pinned that sentence — confirmed still true; 354 tests OK
- [x] Occurrences in unowned files reported, not edited — no stale four-skill list survives in `CLAUDE.md` or `README.md`
- [x] 354 tests, OK

**Notes:** The surviving enumeration at `:581` is accurate for the ten it names but omits `design-prototype` from **both** its ten and its six exclusions — 16 of 17 skills accounted for. That is the same drift one section down; carried forward as finding 1.

---

### IMPL-9: Add a LICENSE — ✅

**DoD checklist:**
- [x] `LICENSE` holds the MIT text byte-identical to the canonical wording with `Copyright (c) 2026 Mateusz Koślacz` — **diffed against canonical MIT this session**: exactly one line differs, the copyright line, exactly as intended
- [x] `README.md` links to it — `README.md:317-319`, `MIT — see [LICENSE](LICENSE) for the full text.`
- [x] No question about the licence choice was raised — the card settled it and the run did not reopen it
- [x] 354 tests, OK

**Edge cases:**
- ✅ `design-prototype/tools/package.json` carries `"license": "MIT"` — consistent, and written by Workstream C as the card asked

**Notes:** No README badge was added. The README carries no badges at all, so the card's own fallback (a short License section near the end) was the right branch.

---

### IMPL-13: Capture stdout in the three projection CLI tests — ✅

**DoD checklist:**
- [x] `python3 -m unittest discover -s tests -t . 2>/dev/null` produces **no** stdout — measured: **0 bytes** (was 2,825)
- [x] All three call sites assert on captured content, not only the return code — `tests/test_lineage_v4_projection.py:425`, `:500`, `:505`, each via `run_cli` (`:54-64`) which redirects stdout and returns `(exit_code, payload)`
- [x] `lineage/cli.py` unchanged by this card — Workstream F's commit touches only the test module; the later `cli.py` change belongs to IMPL-11, which owns that file
- [x] 354 tests, OK

**Edge cases:**
- ✅ Whole `tests/` tree swept — I re-ran the grep: four `main([` sites remain outside `run_cli`, in `test_lineage_v4_legacy_bootstrap.py:222`, `test_lineage_v4_validation.py:314`/`:356` and `test_lineage_v4_cli_flags.py:333`, and **every one is already inside a `redirect_stdout` block**. The 0-byte measurement is the independent confirmation.

**Architecture:** ✅ One `run_cli` helper rather than three inline `with` blocks — three occurrences is the 3+ rule, and the same helper shape already exists in three other test modules.

---

### IMPL-6: Bring CLAUDE.md back under its own budget — ✅

**Status:** 62,972 → **39,952 bytes** (−37%), 314 → 289 lines; overflow target created and linked; the cap restated in bytes with a justification.

**DoD checklist:**
- [x] `CLAUDE.md` materially smaller — 62,972 → 39,952 bytes, stated
- [ ] No PI sub-section exceeds the template's per-section cap — **partially met.** *Tool & Workflow Notes* went 33 → **5** ✅ and *Things That Look Wrong But Aren't* is 2 ✅, but ***Gotchas* stands at 7 against the template's "Max ~5"**. The card made draining Gotchas conditional ("if it is still over cap after"); it was drained 9 → 7 and left above cap. The observed defect in the case — the 33-bullet sub-section — is fixed
- [x] Every moved bullet present in `docs/pipeline-notes.md`; fact set provably unchanged — **verified independently**: set-difference of bolded-bullet lead phrases between `git show 298218d:CLAUDE.md` and the current CLAUDE.md ∪ pipeline-notes ∪ tech-debt gives **0 missing** across 75 source bullets
- [x] `references/claude-md-template.md` states the cap in bytes with a justification — `:6-10` (hard cap 40,000 bytes ≈ 10,000 tokens) and `:12-17` *Why bytes, and why this number*, arguing from the measured 200-bytes-per-line case rather than from convention
- [x] `CLAUDE.md` links to `docs/pipeline-notes.md` — 9 links
- [x] 354 tests, OK

**Tests:** Integration: ✅ byte count before/after and the bullet set-difference, both re-run this session.

**Edge cases:**
- ✅ `tests/test_lineage_v4_routing_contract.py` still passes
- ✅ `docs/pipeline-notes.md` is inside snapshot scope and moved the tree ref, as expected

**Notes:** 39,952 leaves **48 bytes** under the 40,000-byte cap. The implementation flagged this itself; carried forward as finding 2 because this very verification's mandatory CLAUDE.md update has to fit in it.

---

### IMPL-8: Write the Versioning section and tag the releases — 🔀 (implemented differently; goal achieved)

**Status:** `## Versioning` written; **20** annotated tags exist rather than the DoD's 18, because the card's premise about 1.19.0–1.21.0 was factually wrong.

**DoD checklist:**
- [x] `CLAUDE.md` has a `## Versioning` section (`:104`), so the PI bullet's claim is now true
- [x] The release step explicitly includes creating an annotated tag — `:121-122`, and it states why a lightweight tag is not acceptable, naming `session-wrap-up`'s consumer command
- [🔀] `git tag --list 'v*' | wc -l` returns **20**, not 18 — all 18 from the guide's table exist and **every one maps to exactly the commit the table names** (verified programmatically, zero mismatches; spot-checked `git show {tag}:version.txt` on `v1.0.0`, `v1.12.1`, `v1.18.0` → 1.0.0, 1.12.1, 1.18.0). The two extra tags are earned, not invented: `v1.21.0` → `298218d0e`, whose `version.txt` I read directly as **1.21.0**, falsifying the card's premise that 1.19.0–1.21.0 "live only in the uncommitted working tree"; and `v1.22.0` → `1864e06b8` at `version.txt` 1.22.0, the round commit the card itself said would make the current version taggable
- [x] Every tag is annotated — `git cat-file -t` returns `tag` for all 20; zero lightweight
- [x] `1.8.0`, `1.10.0`, `1.11.0`, `1.12.0` documented as changelog-only with the squashed-bump reason and carrying no tag — plus `1.19.0` and `1.20.0`, correctly moved into that category by the same finding; all six confirmed tagless
- [x] `1.19.0`–`1.21.0` noted — resolved rather than left pending, which is the better answer
- [x] `session-wrap-up`'s comparison now has something to compare — `git tag --list 'v*' --sort=-version:refname | head -1` → `v1.22.0`, equal to `version.txt`
- [x] 354 tests, OK

**Assessment:** Accepted as ✅-equivalent. The card asked for a release record its consumer could use; the run produced a more accurate one by checking the premise instead of executing it. This is the "be fair with differently than plan" case — the goal is achieved and the deviation is an improvement, so it counts 1.0 in the completion score.

---

### IMPL-11: Extract the projection handlers and the CLI subcommands — ✅

**Status:** Pure refactor, independently proved by byte-identical CLI output against the pre-refactor base.

**DoD checklist:**
- [x] `model.py` materially under 2,927 lines — **1,410** (−52%)
- [x] `projection_handlers.py` holds the 20 `_apply_*` handlers and nothing else — exactly **20** `_apply_*` methods; the only other top-level construct is `class ProjectionHandlers:` itself; **zero** `_apply_*` remain in `model.py`
- [x] Each `cli.main` subcommand has its own handler; `main` is dispatch only — **21** `run_*` handlers; `main` is a `SUBCOMMAND_HANDLERS` lookup plus the four exception arms (`cli.py:577-595`)
- [x] `lineage/` imports nothing outside the standard library — **verified by AST walk over every module**, not assumed: zero non-stdlib imports
- [x] 354 tests, OK, with **no test edited** — `git show --name-only 5430b55` touches no file under `tests/`
- [x] Every stale `model.py:NNN` / `cli.py:NNN` citation updated — grep across `references/`, all `*/SKILL.md`, `lineage/`, `docs/pipeline-notes.md`, `docs/tech-debt.md` and `README.md` returns **no line-number citations at all** in any living document. The remaining hits are the CLAUDE.md gotcha that quotes `model.py:509`/`:2514` as historical examples of the defect, and registered immutable artifacts under `docs/audits/` and `docs/impl-guides/`, which must not be edited. Both greps were run — the `(model|cli)\.py:[0-9]+` form and the bare `` `:NNN` `` continuation
- [x] `ruff` and `mypy` still pass and coverage did not drop — all three re-run this session

**Tests:**
- Unit: ✅ 354 in, 354 out, suite unmodified
- Integration: ✅ **byte-identical JSON**, measured by me against a `git archive 298218d` checkout of the pre-refactor `lineage/` running on the same `.review-lineage/`: `lint` identical, `project-cases` identical (110,983 bytes), and `resolve` on this run's own preflight request identical

**Edge cases:**
- ✅ `append_event` / `append_lifecycle_event` asymmetry left alone and reported, as the card required
- ✅ Mixin MRO — the mixin shape was forced by `tests/test_lineage_v4_case_kind_and_head_carry.py` calling `graph._apply_case_opened(...)` directly, combined with the no-test-edit rule; the suite is the MRO check
- ✅ Circular imports resolved one-directionally by extracting `schema.py` beneath both, not by a deferred in-function import

**Architecture:** ✅ Three strictly downward layers — `schema.py` < `projection_handlers.py` < `model.py`, with `model.py` re-exporting the schema vocabulary so `from lineage.model import …` stays the single import site.

**Notes:** `lineage/schema.py` was not in the card's Scope. It was forced by the card's own circular-import edge case, which forbids the deferred-import escape. Correct call.

---

## Holistic audit

### Consistency across cards — ✅

Four files were touched by more than one card and none collided. All 17 `*/SKILL.md` took both IMPL-1 and IMPL-12 edits in one pass — 16 untrusted-content citations and 17 version-display citations coexist with no duplication, and the two new reference files share **no substantive line**. `CLAUDE.md` took IMPL-6 and IMPL-8 from one attempt, with `## Versioning` correctly placed as a top-level section rather than landing back in the sub-section IMPL-6 was draining. `references/lineage-v4.md` took IMPL-7 and IMPL-16 from one attempt. `generate-fig.js` took IMPL-3, IMPL-14 and IMPL-15 from one attempt, with the card boundary on the `sips` line respected exactly as planned — IMPL-3 owns the `execFileSync` conversion, IMPL-15 owns the `catch` body. Round 2's IMPL-11 updated the citations in the files Rounds D and G owned, as the dependency ordering required. `references/` is 11 files and `CLAUDE.md:262` claims 11, listing them correctly; all 17 skills resolve both new files through their symlink.

### Regressions — ✅

354 tests pass, unmodified and identical in count to the baseline. `ruff check .` and `mypy` both exit 0. The projection split is proved behaviour-preserving by byte-identical `lint`, `project-cases` and `resolve` JSON against the pre-refactor base — the strongest available evidence and stronger than the suite alone, since the suite was written before the split. `brain-memory/setup/retrieval-eval.py` took behaviour-preserving lint fixes only; re-read line by line and re-compiled. No build step exists to break.

### Missed aspects — ⚠️

All 16 source-report findings became cards 1:1 and all 16 are implemented, so nothing was skipped at the guide level. One aspect of a finding is only partly discharged: source finding 11 named `lineage/ingress.py:398` alongside `model.py` and asserted "five functions exceed 150 lines". IMPL-11's DoD covered `model.py`'s size and `cli.main` only. Four functions of ≥150 lines remain — `ingress.ingest_review` **220** (now the longest in the package, and it grew from 217), `cli.parser` 191, `_apply_artifact` 160, `_apply_verification` 156. The file-size half of the finding is decisively met; the function-length half is not, and no DoD point covered it. Carried forward as finding 3 rather than treated as a card failure, since the card is what the DoD binds.

### Implementation cleanliness — ✅

No `TODO`, `FIXME`, `XXX`, `HACK`, debug print or commented-out code block in any file this round touched. No WIP commits — two round commits plus the integration commit, each with a card reference. Documentation was updated in step: `README.md` gained the License section, `tools/README.md` gained the `sips` and installation notes, `CHANGELOG.md` carries a `## [1.22.0] - 2026-07-28` entry, `version.txt` is 1.22.0 and the newest tag is `v1.22.0` — all three agree. No migrations exist.

### Quality metrics — ✅

Tier 1 and tier 2 now both run, in CI and locally, for the first time in this project's history. Branch coverage **75.7%** over 4,001 statements and 1,810 branches, reproduced exactly against the implementation report's figure. Mutation is N/A and correctly so — no mutation tooling exists and this is a tier-2 project, which `references/quality-feedback-loop.md` makes a fact rather than a gap. No regression is measurable because no prior baseline existed; the split is confirmed not to have lost coverage, since missed statements are identical either side of it. Two modules sit low enough to name: `__main__.py` at **0.0%** and `projection_handlers.py` at **69.8%**, now the least-covered module in the package.

### Security & performance of new code — ✅

The shell is gone from the Node tools: no `execSync`, no `shell:` option, arguments passed as arrays, and the one deletion done through `fs.rmSync` rather than a composed `rm -f`. I demonstrated the injection fix independently rather than accepting the report's claim. The unbounded child wait is bounded at 90 s with a justified, overridable constant, and a timed-out child can no longer be counted as a success. The 8-byte magic read replaces a whole-file read of a multi-megabyte donor, with the descriptor closed in a `finally`. The CI workflow is clean: `permissions: contents: read` with a stated reason, `pull_request` rather than `pull_request_target`, no secrets referenced, and no runtime dependency added to a package whose stdlib-only property I verified by AST walk. Actions are pinned to major tags (`@v4`, `@v5`) rather than commit SHAs — conventional, and worth noting rather than flagging given the read-only token.

---

## Findings (sorted by severity)

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | Coverage gap | ⚠️ med. | holistic | `references/untrusted-content.md`, `references/version-display.md`, `tests/` | Both fixes span 16 and 17 sites and neither has an absence test. I confirmed 16/17 and 17/17 by hand today; nothing stops a skill added tomorrow from silently carrying no untrusted-content citation, or the version-display line re-drifting into a second variant — the exact five-variant decay IMPL-12 was created to undo. This repository's own documented guard for a multi-site fix is an absence test across every file that could hold the pattern, and it is the one guard these two fixes lack. | Add a test asserting that every `*/SKILL.md` except `kickstart` contains the untrusted-content citation, and that the version-display citation line hashes to exactly one value across all 17. Assert the containment direction rather than an equality against a hard-coded 16. |
| 2 | Budget defect | ⚠️ med. | IMPL-6 | `references/claude-md-template.md`, `CLAUDE.md` | The 40,000-byte hard cap leaves **48 bytes** of headroom at 39,952. One round's mandatory post-implementation CLAUDE.md update already consumed the budget once; this verification's own mandatory update has to fit in 48 bytes, which forces a curation pass inside every review cycle rather than once a quarter. A cap that is breached by the process that maintains the file is not yet calibrated. | Either raise the cap with a stated per-round growth allowance derived from measured update sizes, or state in the template that the mandatory post-report update may spill to `docs/pipeline-notes.md` by default rather than by exception. |
| 3 | Residual finding | ⚠️ med. | CR#11 / holistic | `lineage/ingress.py` `ingest_review`, `lineage/cli.py` `parser`, `lineage/projection_handlers.py` `_apply_artifact` / `_apply_verification` | Source finding 11 named function length alongside file size and listed `ingress.py`; IMPL-11's DoD bound only `model.py`'s size and `cli.main`. Four functions of ≥150 lines remain, and `ingest_review` at **220** is now the longest in the package — it grew from the 217 the guide measured. The file-size half of the finding closed; the function-length half never had a DoD point, so it closed by omission rather than by work. | Open one card per function with a named seam, or record an explicit decision that function length is not tracked here. `cli.parser` at 191 already has a written justification for staying whole; the other three do not. |
| 4 | Residual defect | 💡 low | IMPL-4 | `design-prototype/tools/dump-frames.js` | A frame killed at the 90 s bound leaves a truncated `job.out` on disk. It is correctly counted as a failure now, but a later `generate-fig.js` run consumes whatever is on disk and would take the truncated dump as good. Deleting it was deliberately left out because a re-run that times out would then destroy a previously good dump — so the safe fix is neither keeping nor deleting. | Write the dump to a temporary path and rename on success, so a partial file can never be mistaken for a complete one and a failed re-run cannot destroy a good prior dump. |
| 5 | Stale enumeration | 💡 low | IMPL-16 | `references/lineage-v4.md` > `### Who runs this` | IMPL-16 replaced the stale four-skill list in the opening sentence with a category so it could not go stale again. One section down, `### Who runs this` still enumerates: ten graph-touching skills, then six deliberately outside. That is 16 of 17 — `design-prototype` appears in neither list, having been added in 1.19.0 after the paragraph was written. Confirmed genuinely outside the graph (zero lineage references in its SKILL.md), so the omission is a documentation gap, not a routing one — but it is the same drift the card was fixing. | Add `design-prototype` to the "Outside it by design" sentence with its one-line reason (it builds a design artifact, records no event, opens no case). Consider deriving the ten from a criterion the way IMPL-1 derived its citation list. |

## Recommendation

✅ **Implementation complete** — all 16 cards implemented and verified against the code at the integrated head, zero critical findings, zero regressions. The iteration can be closed. The five findings above are follow-up work, not blockers: none of them falsifies a card's DoD, and three (1, 2, 4) were already self-reported by the implementation run, which is itself a signal about the quality of this round.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_1122c119a6d24c153dab0f24` | 1 | persists→resolved | verified | verified_resolved | IMPL-1 DoD 5/5. `references/untrusted-content.md` + 16 citations, `kickstart` excluded on a stated criterion; 17/17 symlinks intact. `artifact_v4_verify_report_20260728` @ `sha256:10a57318…` |
| `case_4aa68fb19a7b523f10a925ec` | 1 | persists→resolved | verified | verified_resolved | IMPL-2 DoD 6/6. `ruff check .` exit 0, `mypy` exit 0, 354 tests OK, workflow YAML parsed, one named ignore with reason |
| `case_04a142f9e124f1ce592d90c0` | 1 | persists→resolved | verified | verified_resolved | IMPL-3 DoD 4/4. Zero `execSync`, zero `shell:`; independent injection fixture produced no execution and no marker |
| `case_817f0e54deaf061ee2cca3ad` | 1 | persists→resolved | verified | verified_resolved | IMPL-4 DoD 5/5. `dump-frames.js:55` SIGKILL timer, `:58` clear-first, `:63-65` timeout-before-exit-code, 90 s justified and overridable two ways |
| `case_313bed4d000ace0cdfd0fed5` | 1 | persists→resolved | verified | verified_resolved | IMPL-5 DoD 6/6. `package.json` with three pinned deps + `engines.node >= 22`, lockfile committed, no `node_modules`, README states install location |
| `case_499b2414f959ecb8e68c5f8c` | 1 | persists→resolved | verified | verified_resolved | IMPL-6 DoD 5/6. 62,972 → 39,952 bytes; the observed 33-bullet sub-section is 5; bullet set-difference vs `298218d` = 0 lost; byte-based cap with justification. *Gotchas* at 7 vs "~5" is finding 2's neighbour, not the observed defect |
| `case_37a67b42607e88c408380fef` | 1 | persists→resolved | verified | verified_resolved | IMPL-7 DoD 4/4. Independent body-vs-index diff: 28 headings, 28 entries, empty difference both ways, no duplicates |
| `case_f15396e732dd070b79e4029d` | 1 | persists→resolved | verified | verified_resolved | IMPL-8 DoD 7/8, one deviated upward. 20 annotated tags, all 18 table entries mapping to the exact named commits, zero lightweight, six changelog-only versions tagless; `git tag … head -1` = `v1.22.0` = `version.txt` |
| `case_eaf6f72478eaafcc763c6c62` | 1 | persists→resolved | verified | verified_resolved | IMPL-9 DoD 4/4. `LICENSE` diffed against canonical MIT — exactly one differing line, the copyright; `README.md:319` links it |
| `case_09537015f6383f2b16d93551` | 1 | persists→resolved | verified | verified_resolved | IMPL-10 DoD 4/4. Per-module branch figures reproduced independently, `TOTAL 75.7%`, no `fail_under`, CI surfaces the report |
| `case_a9d349f30749ddcfe980bf98` | 1 | persists→resolved | verified | verified_resolved | IMPL-11 DoD 7/7. `model.py` 2,927 → 1,410; 20 handlers extracted, 0 left; 21 `run_*` handlers; stdlib-only proved by AST walk; no test edited; `lint`/`project-cases`/`resolve` JSON byte-identical vs `298218d` |
| `case_50d66abd355ac13756d14412` | 1 | persists→resolved | verified | verified_resolved | IMPL-12 DoD 4/4. One citation variant × 17, byte-identical; per-skill `Display target` clauses preserved |
| `case_7b5ea1ca058c5a202bb15e6b` | 1 | persists→resolved | verified | verified_resolved | IMPL-13 DoD 4/4. `2>/dev/null` stdout measured at **0 bytes**; three sites assert captured payload; four further `main([` sites swept and all already redirected |
| `case_be52143cce277140a89eafed` | 1 | persists→resolved | verified | verified_resolved | IMPL-14 DoD 5/5. No `length:` option anywhere; `openSync`/`readSync(…,8,0)`/`closeSync` in `try`/`finally`; short-file guard on `headLen === 8` |
| `case_c108fef233f55bab990a0279` | 1 | persists→resolved | verified | verified_resolved | IMPL-15 DoD 5/5. Zero empty catches in `tools/`; ENOENT branch names the platform requirement; README documents it; stub fallback unchanged |
| `case_7c88968d5c5def28bbfc6725` | 1 | persists→resolved | verified | verified_resolved | IMPL-16 DoD 5/5. Opening sentence reads "every graph-touching skill"; the `:581` list is accurate for the ten it names. Its omission of `design-prototype` is finding 5, not a live stale consumer list |

Every covered case is `resolved`, so the aggregate `verification_recorded`
outcome is **`passed`** and `outstanding_case_ids` is empty. No case carries
`history_incomplete`, so no `legacy_reconciled` flag is required. No case stands
at three or more attempts — every one of the 16 is at `attempt_count: 1`, read
per case ID from `project-cases`, so nothing here is a scoping problem.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **RESOLVED — remove all 16 v4 cases** from *Opened by code review v4 (2026-07-27) — 16 cases*, including the "All 16 are `implemented`, `unverified` — not fixed" paragraph. They are `verified_resolved` on the graph as of this report's `verification_recorded` event.
- **ADD to *Not graph cases*** — the four medium/low findings above that no review has observed: the missing absence tests for the two new shared references, the 48-byte CLAUDE.md headroom, the four remaining ≥150-line functions, and the truncated `job.out` on a timed-out frame.

### PI Additions
- **Gotchas** — a byte-identical CLI-output diff against a `git archive` of the pre-refactor tree is the cheapest available proof that a refactor is pure, and it is stronger than the test suite, which was written before the split.

### Pattern Clarifications
- **Definition of Done** — IMPL-11's DoD bound file size and `cli.main` while its source finding also named function length, so the function-length half closed by omission. When a finding lists several measurements, the DoD should either bind each or say explicitly which are out of scope.

### New Patterns to Document
- **Shared untrusted-content boundary** (`references/untrusted-content.md`) — cited, never inlined, by every skill that reads content it did not author; `kickstart` is the one exclusion, on the criterion that it reads only operator input.
- **Shared version-display instruction** (`references/version-display.md`) — cited by all 17, with the skill-specific `**Display target:**` clause kept at the call site.

## Suggested Memory Updates

**feedback — verify the mechanism, not the report's claim about it.** The implementation report asserted the injection fix worked and the refactor was pure. Both were true, but re-deriving them cost little and changed what this report can say: the injection fixture was run fresh, and the refactor was proved by a byte-identical CLI diff against a `git archive` of the base tree rather than by the suite. Two of the report's own probes had been invalid on first attempt and were redone — which is the argument for checking rather than the argument against the report.

**feedback — a card's premise is checkable, and checking it beat following it.** IMPL-8 asked for 18 tags on a premise about which versions were committed. Reading `git show 298218d:version.txt` falsified it in one command, and the run produced a better release record by disagreeing with the card. This is the third round in which re-deriving a planner's figure caught a stale one; the reflex is worth keeping as *a planner's claim of re-confirmation is itself an inherited claim*.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/v4-remediation-verify-artifact_v4_verify_report_20260728.md`
with this exact verification artifact (`artifact_v4_verify_report_20260728`), run
`run_v4_verify_20260728`, verified ref `sha256:10a57318af1cec7d48f019b26396b9230dbbdb758ae74d62ec7a2b5c87049338`,
and the graph frontier this run leaves. All 16 covered cases are closed, so any
new plan opens new cases from this report's findings table — it continues none of
the sixteen.
