# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-03 13:57:06
- **Branch:** main
- **Commit:** `e40c487ac16ebd7f7303d45f5d6ac8416b1f63f6` — docs: implementation report for v10 mediums [IMPL-1..IMPL-21]
- **Impl guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-impl-report-20260803-1330.md`
- **Source reports:** `docs/audits/code-review-report-v10.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.6.0
- **Session:** fresh — no implementation context carried in; every claim below re-derived from the tree
- **Verification tier:** high (Opus 5). The strongest implementation tier in the guide was `high`;
  the adapter's rule "verification never runs below the implementation tier" is satisfied.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 21 |
| ✅ Implemented | 20 (95%) |
| ⚠️ Partial | 1 (5%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 62 |
| DoD points met | 61 (98%) |
| Tests required | 21 cards' scenarios |
| Tests existing | 21 (100%) |
| Tests passing | 233 / 233 (150 Python + 83 Node) |
| Branch coverage (changed files) | Node: per-file branch floors, all 16 inventory files green. Python: line-based by IMPL-15's design — `finding_guard.py` 85%, `tools/` 54%, both at the enforced floor |
| Mutation score (changed files) | N/A as tooling (excluded by triage). 12 independent scratch mutants run in this verification; **12/12 caught** |
| New findings (holistic audit) | 5 |

## Completion score: 98%

Calculate: (20 * 1.0 + 1 * 0.5) / (21 − 0) * 100 = 97.6% → **98%**

### Gates re-run independently at `e40c487`

| Gate | Result |
|---|---|
| `coverage run -m unittest discover -s tests -t .` | 150 tests, OK |
| `coverage report --include='references/finding_guard.py' --fail-under=85` | 85%, pass |
| `coverage report --include='tools/*' --fail-under=54` | 54%, pass |
| `finding_guard.py check --root . --base HEAD` | ok (68 findings, 47 cards, 43 open) |
| `finding_guard.py check --root . --base da1ef69` (whole round) | ok — no committed artifact rewritten across the round |
| `tools/skill_payload_budget.py` | ok, 243,455 B total, largest design-prototype 39,579 B (over-target, under cap) |
| `ruff format --check .` / `ruff check .` / `mypy` | clean |
| ShellCheck (severity=error) over all tracked `*.sh` | clean |
| `npm run test` | 83/83 |
| `npm run test:coverage` | passed, receipt emitted |
| `npm run format:check` / `npm run lint` | clean |
| npm audit policy | 0 advisory paths, 0 approved exceptions |
| Skill symlink contract (18 × `{skill}/references`) | all present and resolving |

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-1` | verified | `29e2561`; isolated two-sided probe — a `docs/*.md` Python fence is reformatted without the exclude and silently skipped with it; `.` discovery 90 files vs 291 under `docs/` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-2` | verified | `29e2561`; single commit deletes all three targets, greps resolve only to `docs/` + CHANGELOG, baseline schema id unchanged, Node 83/83 |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-3` | partial | `29e2561`; 18/18 cite the reference exactly once and the off-by-one wording is gone, but 4 skills name no display target — see `IV-01` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-4` | verified | `620285f`; AGENTS.md semver-free, three gate lists byte-consistent with `tests.yml`, both drift directions reddened in scratch probes |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-5` | verified | `29e2561`; scratch reintroduction of `18-23` reddens `test_every_documented_area_range_aligns_with_the_split` naming the skill and range; N derived from `review-areas.md` headings |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-6` | verified | `29e2561`; two-sided revert-check — `AMDRT`→`AMDR` reddens 1 test, dropping `is_symlink` reddens 2, neither reddens the other's; pre-change guard derives the identical 68/47/43 |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-7` | verified | `29e2561`; four CLI probes (nonexistent + file root × check/open) all exit 1 naming the resolved path; empty dir outside Git still warns and exits 0 |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-8` | verified | `29e2561`; both files state the same boundary and the same escalation trigger, `FINDING_TOKEN` untouched, zero `HAND-` rows in `docs/audits/` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-9` | verified | `29e2561` + `620285f`; independent re-measure — all five families' recorded max equals the live max and names the same skill; docstring states both error directions |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-10` | verified | `29e2561` + `c1de7bc`; wrap-up's documented tag query returns `v5.6.0` = `version.txt`; zero `impl-save/*` remain; both bump procedures write the tag they read; sweep line in `runtime-execution.md` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-11` | verified | `29e2561`; citations at vault-review PREPARATION, brain-memory RECALL, open-threads foreign-root conditional |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-12` | verified | `29e2561`; three inbound refs; the fenced Polish template carries `ustaleń`/`ustalenia` throughout and keeps slash-commands, `{BC-n}` and state names verbatim |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-13` | verified | `29e2561`; sweep replayed against `da1ef69` descriptions → 4 violations incl. brain-memory at exactly 0.55 on the code-review brief; against HEAD → 0 |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-14` | verified | `29e2561`; dropping `refresh.js` from `required_files` and dropping a scratch `.js` into `tools/` each fail with `INVENTORY_UNFLOORED`; 16/16 disk files floored; refresh.js visible at 45.63% lines |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-15` | verified | `29e2561`; excluding `test_finding_guard.py` drops coverage to 79% and the 85% floor fails; workflow YAML parses; one wrapped run, no extra full run |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-16` | verified | `29e2561`; claude-only `--apply` exits 0 on a hand-built fixture home; restoring the trailing short-circuit reddens exactly 3 tests |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-17` | verified | `29e2561`; 12 contract tests / 4 fixture homes in 1.4 s; three independent awk mutations (user-content print, exit 41, exit 43) each reddened only their own assertions |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-18` | verified | `29e2561`; removing the dangling branch reddens exactly the two dangling tests while the foreign-valid-link test stays green |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-19` | verified | `29e2561`; reverting `path.resolve` to `path.join` reddens the relative-directory seam test (`render.test.js:68`); 3/3 green on the tree |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-20` | verified | `620285f`; round-trip test 2/2 green, corrupting 8 base64 bytes reddens both; donor and `.kiwi` source are ASCII text, zero binary blobs added in the round; SKILL.md names the manual acceptance step |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#IMPL-21` | verified | `620285f`; pre-refactor `doctor.sh` from `da1ef69` and current `doctor.sh` produce byte-identical output on one fixture home (`sha1 d6322f5c…`); all 14 extracted names defined exactly once; partial-delete guard fires |

---

## Per-card verification

### IMPL-1 — Exclude immutable document trees from the ruff format gate ✅

**Status:** Implemented and independently probed in both directions.

**DoD checklist:**
- [x] `ruff format --check .` and `ruff check .` pass — 90 files formatted, all checks passed
- [x] Scratch-fence probe passes and is recorded — reproduced here in an isolated tree: without
      `extend-exclude` a `docs/bad.md` with a mangled Python fence gives "1 file would be
      reformatted"; with it, nothing
- [x] All other Python gates stay green — mypy, ruff check, budget, guard all clean

**Tests:** Integration only, as the card specified. No permanent test, deliberately — a future
removal of the exclude fails loudly on real `docs/` content.

**Edge cases:**
- ✅ `.review-lineage-archive/` excluded (`pyproject.toml:28`)
- ✅ `references/*.md` deliberately kept in scope — verified by differential discovery counts
  (`.` = 90 files; excluding `references` drops it to 57, so 33 reference files are still checked)

**Architecture:** ✅ One config line, no new mechanism.

**Notes:** The counter-probe method used during implementation (`--extend-exclude=''`) is not a
valid negative control — ruff's inline `--config` *extends* the file config rather than replacing
it (measured: `--config 'extend-exclude = ["references"]'` moved the count 90 → 57). The isolated
two-tree probe above is what actually establishes the claim, and it holds. See `IV-05` for the
one over-broad match this exclude also catches.

---

### IMPL-2 — Delete the dead Python-coverage checker cluster ✅

**Status:** All three targets gone in one commit.

**DoD checklist:**
- [x] Greps for all three names return only historical `docs/` artifacts (plus the CHANGELOG entry
      recording the deletion, which is a history record, not a live reference)
- [x] `npm run test` 83/83, `npm run test:coverage` green, full Python suite 150/150
- [x] One commit contains the whole deletion — `29e2561` shows the script, the two fixtures and the
      baseline edit together

**Tests:** Integration — `test:coverage` still enforces the node section after the deletion. ✅

**Edge cases:**
- ✅ Baseline `schema` field kept at `design-prototype/executable-quality-baseline/v1`; the checker
  does not validate section presence, so the id needed no bump

**Architecture:** ✅ Deletion only; `quality/` now holds five live files.

---

### IMPL-3 — One home for the version-display rule ⚠️

**Status:** The 13 planned files are done; the DoD's 18-skill display-target criterion is not met
for four skills.

**DoD checklist:**
- [x] Grep for "parent dir" / "skip silently" version wording finds nothing outside
      `references/version-display.md` and historical `docs/` — the single remaining occurrence in
      the reference is its *correct* two-hops-up wording
- [ ] All 18 skills cite the reference exactly once, **each naming a display target** —
      **PARTIAL**: 18/18 cite it exactly once, but `conversion-review/SKILL.md:13`,
      `legal-review/SKILL.md:12`, `merge-reviews/SKILL.md:11` and `ux-review/SKILL.md:12` name no
      target. `version-display.md:14-15` requires one ("Each skill names its own target on the line
      that cites this file"), and CR-06's own recommendation named the per-skill target as the
      pattern to spread
- [x] Payload budget and behaviour suite pass

**Tests:** Integration — behaviour suite green; budget re-record landed in IMPL-9 as planned. ✅

**Edge cases:**
- ✅ Per-artifact targets differ correctly (impl-guide → guide metadata header; impl-verify →
  report metadata; open-threads → snapshot metadata header; wrap-up → start of output)

**Architecture:** ✅ Single authority established; 12 paraphrases replaced by one-line citations.

**Notes:** The card's `#### Scope` lists only 13 files, so the four gaps sit outside the card's
stated file list but inside its DoD — an internal contradiction in the card, not sloppy execution.
The implementer flagged it in the impl report's Warnings. It is still a measurable, verifiable gap
against the criterion, and against the source finding's own recommendation, so the row is `partial`
and `IV-01` carries it forward. The remaining net byte change across all SKILL.md files is
+1,301 B, but that total is dominated by IMPL-11/12/13/20 additions; IMPL-3's own edits shrink
every file it touched (e.g. kickstart's block 232 B → 129 B).

---

### IMPL-4 — Entry-point docs stop duplicating facts; version invariant gets a test ✅

**Status:** Implemented; both drift directions independently reddened.

**DoD checklist:**
- [x] No literal toolkit semver in AGENTS.md — regex sweep returns nothing
- [x] Gate lists match `tests.yml` — CLAUDE.md, AGENTS.md and README.md carry the identical
      17-command block, step-for-step with the workflow
- [x] New test red when any copy drifts — scratch probes: `version.txt` → `9.9.9` reddens
      `test_version_copies_agree_on_the_live_tree` naming all three sources; appending
      `Current version: 5.6.0` to AGENTS.md reddens `test_agents_md_names_no_literal_toolkit_semver`
- [x] Full Python suite green

**Tests:**
- Unit: ✅ 4/4 (`test_version_consistency.py`), including a temp-tree drift fixture and a
  matching-copies non-vacuity case

**Edge cases:**
- ✅ CHANGELOG `## [x.y.z] - date` parsed newest-first
- ✅ The bump trio stays honest — the test is exactly what catches a partial bump

**Architecture:** ✅ New test module beside the others; no new runner.

**Notes:** The test is ~113 lines rather than the card's "~10 lines" hint. The hint was a sizing
guess, the DoD was behavioural, and the extra length buys the temp-tree non-vacuity cases. Not a
deviation worth a finding. The local npm-audit gate is documented as a portable two-liner rather
than CI's artifact-upload plumbing — I re-ran that exact two-liner and it passes.

---

### IMPL-5 — Area 24 back into both review flows; cluster split gets one home ✅

**Status:** Implemented with an invariant-derived guard.

**DoD checklist:**
- [x] No "18-23" outside historical `docs/`
- [x] The range test is red under a scratch reintroduction — appending `areas 18-23` to
      latest-changes-review fails with "23 not found in {4, 8, 13, 17, 24} … the rest of that
      cluster is silently dropped", naming both the document and the range
- [x] Behaviour suite + payload budget green

**Tests:**
- Unit: ✅ 3 tests — inventory contiguity, split tiling, per-document range alignment

**Edge cases:**
- ✅ Prose ranges are seen: extraction runs over every line containing "area", not just tables

**Architecture:** ✅ The ranges live only in `references/review-areas.md:6-13`; all three review
skills cite the block instead of restating it.

**Notes:** The guard derives `N` from `review-areas.md`'s own `### N.` headings, so adding area 25
moves every assertion with it — this is the "derive the guard from the invariant" rule honoured,
not the twice-recorded narrow-guard failure.

---

### IMPL-6 — Close the typechange and symlink immutability bypasses ✅

**Status:** Both halves implemented and independently proven independent.

**DoD checklist:**
- [x] Committed file→symlink typechange vs pre-change base fails naming the artifact
- [x] A symlinked artifact fails discovery loudly even with no base
- [x] Reverting each half independently reddens exactly its own test(s) — `AMDRT`→`AMDR` reddens
      only `test_rejects_a_committed_typechange_to_symlink` (49/50); dropping the `is_symlink`
      block reddens only the two discovery tests (48/50). Neither revert touches the other's tests
- [x] Full Python gates green; live corpus derivation unchanged — the `da1ef69` guard and the
      current guard both derive `68 findings, 47 cards, 43 open` on today's corpus

**Tests:**
- Unit: ✅ scratch-repo CLI fixtures in the rename-test style
- Integration: ✅ `check --base HEAD` and `--base da1ef69` on the live repo

**Edge cases:**
- ✅ Both directions covered by `T`; the docstring says only file→symlink is regression-tested and
  why (`finding_guard.py:487-494`)
- ✅ A byte-identical symlink target is still rejected — stated in `_discover`'s docstring and
  enforced unconditionally

**Architecture:** ✅ Sits one line from the `--no-renames` fix it mirrors, with a matching docstring.

---

### IMPL-7 — Fail fast on a nonexistent `--root` ✅

**Status:** Implemented; all three CLI cases probed directly.

**DoD checklist:**
- [x] Nonexistent path and file-as-root both exit non-zero with a path-naming ERROR, for `check`
      **and** `open` — 4/4 probes: `ERROR: --root … is not an existing directory`, exit 1
- [x] Existing empty dir outside Git unchanged — `check` warns and exits 0, `open` prints an empty
      derivation and exits 0
- [x] Full Python gates green

**Tests:**
- Unit: ✅ 5 CLI tests (`test_finding_guard.py:812-869`)

**Edge cases:**
- ✅ Relative `--root` resolving to a valid directory still accepted (`--root .` used throughout
      this verification)

**Architecture:** ✅ Validation before `analyze`, so neither command can report a hollow `ok`.

---

### IMPL-8 — Name the HAND-nn boundary explicitly ✅

**Status:** Documented in both files with one shared escalation trigger; no machinery added.

**DoD checklist:**
- [x] Both files state the same boundary and the same escalation trigger —
      `conversion-review-modes.md:16` and `review-lifecycle.md:19-22`
- [x] Grep result recorded — independently re-run: zero `HAND-` rows in any committed
      `docs/audits/` report
- [x] `finding_guard check` and full gates green

**Tests:** Integration — documentation-only change, contract suites green. ✅

**Edge cases:**
- ✅ The lifecycle line narrows scope without weakening the tracked-prefix guarantee: the
  paragraph above it is unchanged and the new sentence is explicitly labelled "a documented
  exclusion, not a gap"

**Architecture:** ✅ `FINDING_TOKEN` untouched — the repo's "no machinery without a measured
failure" rule respected, with the trigger that would reverse the decision written down.

---

### IMPL-9 — Make the mandatory-path classifier honest, then re-record the figures ✅

**Status:** Classifier fixed, figures current, both error directions documented.

**DoD checklist:**
- [x] latest-changes-review's measured figure includes its unconditional review-areas read —
      asserted structurally (`test_latest_changes_counts_its_unconditional_review_areas_read`),
      not as a byte constant
- [x] Figures re-recorded post-fix and post-C-edits — independently re-measured all five families:
      every recorded `measured_max_bytes` **equals** the live value and names the same skill
      (review 48,717 / delivery 57,882 / experience 103,504 / design 46,190 / memory 51,372)
- [x] Docstring names both error directions — under-count (marker-word phrasing, transitive reads,
      unnamed loads) and over-count (unmarked-but-optional mentions, provenance citations), with
      impl-guide's runtime-execution citation named as the measured over-count case

**Tests:**
- Unit: ✅ `.**`-boundary probe, conditioned-mention probe, list-item non-merge probe

**Edge cases:**
- ✅ Emphasis stripping happens per block, after segmentation, so list items cannot merge —
  pinned by its own test

**Architecture:** ✅ Fix and fixture both inside the behaviour tier; the fixture's
`measured_at_commit` documents both re-record passes.

---

### IMPL-10 — Release tags exist again; impl-save hygiene matches its mandate ✅

**Status:** Tag state repaired and the procedures now write what they read.

**DoD checklist:**
- [x] Both bump procedures create the tag they later read — `start-impl/SKILL.md:273`,
      `session-wrap-up/SKILL.md:258`
- [x] `git tag -l 'v*' --sort=-version:refname | head -1` → `v5.6.0` (the card wrote `v5.5.1`; the
      bump procedure then ran and produced `v5.6.0`, which is the criterion working, not drifting)
- [x] Zero `impl-save/*` tags remain — verified: `git tag -l 'impl-save/*'` returns 0
- [x] `runtime-execution.md` documents the start-of-round sweep (`:128-130`); gates green

**Tests:** Integration — wrap-up's documented query returns the current release, and it equals
`version.txt`. ✅

**Edge cases:**
- ✅ Tags are local; nothing was pushed, and the impl report records that pushing is the
  operator's call

---

### IMPL-11 — Wire the untrusted-content boundary into the two highest-exposure readers ✅

**DoD checklist:**
- [x] All three cite `references/untrusted-content.md` at the named positions —
      `vault-review/SKILL.md:28` (PREPARATION, before the first vault read),
      `brain-memory/SKILL.md:52` (RECALL, covering vault notes and MCP results),
      `open-threads/SKILL.md:22` (conditional on a foreign root)
- [x] Payload budget + behaviour suite green

**Edge cases:**
- ✅ brain-memory SAVE carries no citation — the citation sits in RECALL only, as specified

**Architecture:** ✅ Follows the wired-five preamble pattern.

---

### IMPL-12 — Wire the Polish output profile into its three writing surfaces ✅

**DoD checklist:**
- [x] Three inbound references exist — `brain-memory/SKILL.md:174` (SAVE / "How to write it"),
      `session-wrap-up/SKILL.md:197` (Phase 3c), `references/goal-loop.md:90` (where the Polish
      condition template is introduced)
- [x] The Polish template passes the profile's rendered-prose rule on manual review — the fenced
      block at `goal-loop.md:92-108` uses `ustaleń`/`ustalenia` throughout with zero English
      `findings` tokens
- [x] Payload budget + behaviour suite green

**Edge cases:**
- ✅ Protocol literals kept verbatim inside the template: `/start-impl`, `/impl-verify`,
  `/impl-guide`, `{BC-1..BC-n}`, `completion=100%`, `BLOCKED`, `*-verify-report-*.md`

---

### IMPL-13 — Polish routing triggers and an honest false-positive guard ✅

**Status:** Implemented; the red→green transition reproduced from Git rather than trusted.

**DoD checklist:**
- [x] Every family has a Polish brief routing to its expected owner — 5/5 families
      (review→redo-code-review, delivery→impl-verify, experience→product-review,
      design→design-prototype, memory→brain-memory + session-wrap-up), pinned by
      `test_every_family_has_a_polish_brief`
- [x] The all-skills guard is red on the pre-change descriptions and green on the new ones —
      replayed independently by scoring today's briefs against `da1ef69`'s descriptions:
      **4 violations**, including brain-memory claiming the full-code-review brief at exactly
      **0.550**, the measured case from CR-12. Against HEAD's descriptions: **0**
- [x] Payload budget green — all 18 skills under the hard cap; per-file targets unchanged except
      design-prototype, which was already over target before this round

**Tests:**
- Unit: ✅ matcher scores for the Polish briefs; all-skills sweep with per-brief named allowances

**Edge cases:**
- ✅ Allowances are per-brief dicts with a mandatory non-empty reason, asserted by the test itself —
  no global tolerance
- ✅ Description growth stays inside the budget

**Notes:** brain-memory's description changed "across the whole vault" → "across the entire vault"
(outside IMPL-13's named six). The impl report records it as empirically required to clear the new
sweep; it is meaning-preserving and inside Workstream C's file ownership.

---

### IMPL-14 — Full-inventory Node coverage ratchet ✅

**Status:** Implemented as a disk-derived invariant, not a file list.

**DoD checklist:**
- [x] `npm run test:coverage` green with the full inventory floored — 16 files floored, receipt
      emitted
- [x] Removing any file's entry from `required_files` → checker red — dropping `refresh.js` fails
      with code `INVENTORY_UNFLOORED`
- [x] A scratch extra `.js` dropped into `tools/` → checker red — same code, so the rule is
      genuinely disk-vs-baseline, not baseline-only
- [x] `refresh.js` appears in the coverage report with a floor — 45.63% lines / 95.74% branches,
      up from invisible

**Tests:**
- Unit: ✅ disk-sweep rule against a temp directory fixture, plus a base-name ambiguity test
- Integration: ✅ full `npm run test:coverage` on the real tree

**Edge cases:**
- ✅ Exclusions are one reviewed list — `INVENTORY_EXCLUSIONS` at
  `check-node-coverage.js:19-23`: `eslint.config.js`, `node_modules/`, `test/`

**Architecture:** ✅ The rule lives in the checker; both entry points share it.

**Notes:** The invariant is scoped to `design-prototype/tools/`, so `templates/proto-tools.js`
still escapes — one remaining instance of the class the card was closing. Flagged as `IV-03`,
not a downgrade: the card's own Scope names the tools tree.

---

### IMPL-15 — Python coverage floor for the integrity gate ✅

**DoD checklist:**
- [x] CI fails when finding_guard coverage drops below the floor — scratch-verified here by
      discovering with `-p 'test_[!f]*.py'`: coverage falls to 79% and the step reports
      "Coverage failure: total of 79 is less than fail-under=85"
- [x] Floors equal measured values — both floors are exactly at the measured figure (85% / 54%),
      i.e. a true ratchet with zero slack
- [x] Full gates green locally and the workflow parses as valid YAML

**Tests:** Integration — the workflow's exact commands re-run locally. ✅

**Edge cases:**
- ✅ Same discovery arguments as before; the plain unittest step was *replaced*, not duplicated, so
  CI runtime is unchanged

**Notes:** `coverage` is pinned in the repo's existing range style (`>=7.15.0,<7.16.0`),
consistent with ruff/mypy; CR-45's exact-pin question is untouched, as the card intended.
Coverage is line-based per the card's literal command — the impl report records that a `--branch`
variant measures 83%/47%, a one-flag follow-up if branch floors are ever wanted.

---

### IMPL-16 — A successful apply exits 0 ✅

**DoD checklist:**
- [x] Claude-only `--apply` exits 0 — reproduced on a hand-built fixture home with a stubbed
      `claude` binary and the committed setup vault: exit 0, and a second apply is byte-idempotent
- [x] Codex-present path unchanged; dry-run exits 0 and writes nothing
- [x] ShellCheck at severity=error green

**Tests:**
- Unit: ✅ exit-code tests folded into the IMPL-17 harness. Restoring the trailing
  `[ … ] && note` short-circuit reddens exactly 3 tests, matching the impl report's count

**Edge cases:**
- ✅ Dry-run branch keeps its behavior (`else` arm untouched)

**Architecture:** ✅ Explicit `if … fi` with a comment naming the defect it prevents.

---

### IMPL-17 — Contract tests for the mutating setup paths ✅

**Status:** A harness with proven mutation-catching power, not just present tests.

**DoD checklist:**
- [x] Four fixture-home scenarios present — fresh, marked (stale managed block), foreign (user
      content that must survive), inconsistent (four refusal cases: foreign file at the hook path,
      malformed settings.json, unclosed marker, duplicated start marker)
- [x] Idempotence, backup, refusal and preservation assertions all present — including
      `settings["model"]`, foreign `permissions`, a foreign `PreToolUse` hook, a foreign
      SessionStart command, foreign Codex hooks, and exactly-one-backup-per-changed-file
- [x] A deliberate scratch mutation reddens the harness — three independent mutations run here:
      dropping `!inside { print }` reddens the 3 preservation/idempotence tests; dropping
      `exit 41` reddens only the duplicated-marker refusal; dropping `exit 43` reddens only the
      unclosed-marker refusal. **3/3 caught, each scoped correctly**
- [x] Runtime proportionate — 12 tests in 1.40 s, no network, `--skip-mcp` throughout

**Edge cases:**
- ✅ Never touches the real `$HOME` — a decoy `$HOME` distinct from `--target-home` is asserted
  clean
- ✅ jq/bash absence skips cleanly with a named reason

**Architecture:** ✅ `tests/test_brain_memory_setup_contract.py` sits beside the doctor tests and
follows their style, as the card permitted ("executor's call").

---

### IMPL-18 — The moved-repo remedy actually recovers ✅

**DoD checklist:**
- [x] Moved-repo fixture: rerun install → link repaired, exit 0
      (`test_moved_repo_rerun_repairs_the_dangling_links`, a physical rename)
- [x] Foreign valid link untouched — pinned by `test_foreign_valid_symlink_stays_untouched`, which
      stays **green** under the revert-check, so the guard is genuinely two-sided
- [x] ShellCheck green; CLAUDE.md's moved-repo gotcha rewritten to the now-true behavior

**Tests:**
- Unit/contract: ✅ 6 tests in `tests/test_install_contract.py`. Removing the dangling branch
  reddens exactly the two dangling tests

**Edge cases:**
- ✅ A dangling link whose dead target is *inside* the current repo is also replaced
  (`test_dangling_link_into_the_current_repo_is_replaced`)

**Architecture:** ✅ Dangling-first, ownership-second ordering inside the existing loop; the
message names both the skill and the dead target.

---

### IMPL-19 — Image links survive a relative render directory ✅

**DoD checklist:**
- [x] Relative-directory render produces a resolving images link — revert-check confirmed:
      restoring `state.path.join` fails `render.test.js:68`
- [x] `npm run test`, coverage ratchet, lint, format green

**Tests:**
- Unit: ✅ 3 tests; relative-dir seam red on the old code, absolute-dir case still green

**Edge cases:**
- ✅ Existing link → early return preserved (`render.js:456`)

**Architecture:** ✅ One-line change through the injected `state.path` seam, no new abstraction.

---

### IMPL-20 — An executable verification path for the `.fig` export ✅

**Status:** The primary route (donor fixture) succeeded; the documented fallback was not needed.

**DoD checklist:**
- [x] `npm run test` exercises generate-fig end-to-end via the committed donor — 2/2 in
      `test/export/fig-export-round-trip.test.js`, covering donor validation, schema compile,
      zstd data chunk, zip container and recovery through `decode`/`inspect`
- [x] No binary file enters the tree — `git diff da1ef69..HEAD --numstat` reports zero binary
      records; the donor is 557 B of ASCII base64 with a 3,859 B UTF-8 `.kiwi` source beside it.
      Ratchet, lint and format green
- [x] `design-prototype/SKILL.md:360-361` names the manual acceptance step explicitly and states
      what CI proves instead ("A green suite is not an imported file")

**Tests:**
- Integration: ✅ round-trip test; existing generate-fig refusal tests still green
- Non-vacuity probe: corrupting the last 8 base64 bytes reddens **both** tests

**Edge cases:**
- ✅ The donor is regenerable — the `.kiwi` source is committed beside it and the first test
  asserts the fixture still matches its source

**Notes:** `node --test test/export/` (directory form) reports a spurious failure because Node
treats the `fixtures/` subdirectory as a test; `npm run test` and the file-form invocation are both
clean, and CI uses `npm run test`. Not a defect in this card's work.

---

### IMPL-21 — One definition point for sync-coupled sibling logic ✅

**Status:** Extraction only, and behaviour-preservation proven by an independent byte-diff.

**DoD checklist:**
- [x] Doctor output byte-identical on a fixture home pre/post refactor — I checked out
      `brain-memory/setup` at `da1ef69`, ran both doctors against one fixture home, and both
      produced `sha1 d6322f5c885defb33ca74e9484fca88a28ff35f2`
- [x] Each extracted constant/helper defined exactly once — all 14 names (5 MCP constants,
      `config_base_for_home`, `codex_binary`, the two expected-config predicates, the two hook
      predicates, `JQ_WITHOUT_OWN_HANDLER`, `strip_session_handler`, `merge_session_handler`)
      have exactly one definition across `lib.sh` + the three scripts
- [x] Shell contract tests, doctor tests, ShellCheck, `npm run test`, `test:coverage`, lint,
      format all green; `evidence-utils.js` entered the inventory with a floor (91.53% lines)

**Tests:** Integration — full shell + Node suites plus the fixture-home doctor byte-diff. ✅

**Edge cases:**
- ✅ `evidence-utils.js` carries a baseline entry with measured values
- ✅ Partial-delete guard verified live: `uninstall.sh` alone in a directory prints
      "brak …/lib.sh. Katalog brain-memory/setup musi pozostać kompletny." and refuses

**Architecture:** ✅ `lib.sh` resolved from `${BASH_SOURCE[0]}` in all three scripts, so the
directory travels as a unit.

**Notes:** The card said "the two Node quality checkers"; the code had **three** copies —
`run-node-coverage.js` held one too, and the executor trusted the code over the card. That is the
right call and is recorded as a deviation. `MCP_REMOTE_SCRIPT` was moved verbatim although it is
dead; `die`/`note`/`plan`/`temp_near`/`backup_once` stayed duplicated at two occurrences by the
3+-occurrence rule.

---

## Holistic audit

### Consistency across cards — ✅

- No two cards contradict each other. The three gate lists (CLAUDE.md, AGENTS.md, README.md) are
  byte-consistent with each other and with `tests.yml`, so IMPL-4's Round-2 timing against
  IMPL-1/2/14/15 worked as planned.
- The IMPL-14 inventory rule and IMPL-21's new `evidence-utils.js` compose correctly — the new file
  entered the baseline with a measured floor rather than tripping `INVENTORY_UNFLOORED`.
- IMPL-9's single-re-record discipline held under a second, orchestrator-level re-record at Round 2
  integration; the fixture's `measured_at_commit` documents both, and every family figure is
  currently exact.
- No duplication was introduced: the shared-mechanism cards (IMPL-3/5/10/21) each collapsed a
  duplicate set to one home, and the single-definition sweep confirms it.

### Regressions — ✅

- 233/233 tests pass (150 Python, 83 Node); every gate in CLAUDE.md's block re-run at `e40c487`.
- `finding_guard.py check --base da1ef69` — the whole round, not just the tip — reports `ok`, so
  no committed lifecycle artifact was rewritten anywhere across the four commits.
- The 18 `{skill}/references` symlinks all resolve.
- The pre-change guard and the current guard derive identical corpus counts, so IMPL-6's filter
  widening changed detection power without changing derivation.
- No downgrade of any card an earlier committed report marked `verified` — this guide's cards have
  no prior verification, so the optimistic-closure downgrade rule does not apply.

### Missed aspects — ✅

- CR-25..CR-45 (21 lows) and the prior round's `IV-01` remain open by explicit operator decision,
  as the guide states. `finding_guard.py open` confirms 43 open refs, which is exactly the 21
  mediums awaiting this verification plus the 21 lows plus `IV-01`.
- CR-04..CR-24 are each addressed by their card; nothing in the source report's medium band was
  silently dropped.
- One in-scope intent is not fully delivered: CR-06's recommendation "cite … everywhere with a
  per-skill display target (the ux-review pattern)" is 14/18 done — see `IV-01`. Note the irony
  that `ux-review`, the named pattern, is one of the four without a target.
- CR-29's unquoted `$bin` was deliberately not fixed (out-of-guide, recorded).

### Implementation cleanliness — ✅

- No debug leftovers, no commented-out code, no contextless TODOs in any changed non-doc file. The
  only `XXX` hits are `mktemp` templates; the only `TODO` hits are skill instruction text about
  finding TODOs.
- CHANGELOG carries a full entry for the round; CLAUDE.md's Quality gates, Current state, and
  Gotchas were all updated (including two genuinely new gotchas).
- Documentation is honest about limits — `design-prototype/SKILL.md` states plainly that the green
  suite is not an imported file.
- No migrations involved.

### Quality metrics — ✅

- **Python:** line coverage, `finding_guard.py` 85% and `tools/` 54%, both exactly at their floors
  and both enforced in CI. Scratch-verified that the floor actually fails (79% when the guard's own
  tests are excluded). Line rather than branch is the card's literal instruction; a branch variant
  would sit at 83%/47%.
- **Node:** 16/16 executable files floored with per-file line/branch/function values; `refresh.js`
  moved from invisible to 45.63% lines. Disk-vs-baseline invariant proven in both directions.
- **Mutation:** no mutation tooling (excluded by triage). I ran 12 independent scratch mutants
  across this verification — ruff exclude, `AMDRT`, `is_symlink`, area range, routing corpus,
  version.txt drift, AGENTS.md semver, coverage exclusion, three awk merge mutations, install
  dangling branch, render `join`, donor bytes — and **every one was caught by the tests that should
  catch it, with no collateral failures**. That is a stronger signal than a mutation score would be
  at this sample size.
- No metric regressed against the impl-report baseline.

### Security & performance of new code — ✅

- The setup contract harness never touches the real `$HOME`, stubs both binaries, always passes
  `--skip-mcp`, and asserts a decoy `$HOME` stays clean — no network, 1.4 s.
- The new disk walk in `check-node-coverage.js` cannot recurse through symlinks (`isDirectory()` is
  false for symlinked directories under `withFileTypes`) and excludes `node_modules/`, so it is
  bounded.
- `--root` validation removes a fail-open path in CI rather than adding one.
- `lib.sh` centralises the MCP endpoint constants; no credential or secret was introduced, and the
  jq handler filters are unchanged in behaviour (byte-identical doctor output).
- No new endpoints, queries, unbounded loops, or retries.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | DoD gap | ⚠️ med. | IMPL-3 | `conversion-review/SKILL.md:13`, `legal-review/SKILL.md:12`, `merge-reviews/SKILL.md:11`, `ux-review/SKILL.md:12` | Four skills cite `references/version-display.md` without naming a display target on the citing line. The reference requires it (`version-display.md:14-15`) and CR-06's recommendation named the per-skill target as the pattern — so the rule these four cite is under-specified for them at run time. IMPL-3's DoD covers all 18 skills; its Scope listed only 13, leaving these four unowned. | Add `display target: …` to each of the four citing lines, naming that skill's real target (`**Toolkit version:**` in report metadata for the three review skills; merge-reviews' consolidated report metadata). Then extend the behaviour suite with a guard asserting every SKILL.md citing `version-display.md` also names a target — derive it from the citation, not from today's file list. |
| IV-02 | Gate gap | ⚠️ med. | holistic (IMPL-21) | `design-prototype/tools/package.json` (`lint`, `format`, `format:check` globs) | The npm globs cover `*.js` and `test/**/*.js` but not `quality/*.js`. IMPL-21 moved shared digest/path helpers into `quality/evidence-utils.js`, now required by three checkers, so the most-shared new code in the round sits outside the shipped lint and format gates. Verified: the directory is clean today only because `npx eslint`/`npx prettier` were run by hand. | Add `"quality/*.js"` to the three globs and re-run `npm run lint` / `npm run format:check`. The directory passes both today, so this is a zero-diff change that closes the blind spot rather than a cleanup. |
| IV-03 | Coverage blind spot | ⚠️ med. | holistic (IMPL-14) | `design-prototype/templates/proto-tools.js`; `design-prototype/tools/quality/check-node-coverage.js:26-42` | IMPL-14's disk-derived inventory is rooted at `design-prototype/tools/`, so a `.js` under `design-prototype/templates/` escapes it. `proto-comments.js` happens to be floored (a test loads it), but `proto-tools.js` has no floor and is invisible to the ratchet — the same "a file the ratchet cannot see" class the card set out to close, one instance short. | Either widen the inventory root to every repo `.js` under `design-prototype/` (keeping the single named exclusion list), or floor `proto-tools.js` explicitly and state in the checker why `templates/` is scanned differently. Prefer the first: it restores "nothing on disk escapes the ratchet" as the invariant. |
| IV-04 | Ratchet slack | 💡 low | holistic (IMPL-14) | `design-prototype/tools/quality/executable-quality-baseline.json` (`node.minimum_tests`) | `minimum_tests` is 52 while the suite now runs 83 — a 31-test window in which tests could be deleted without tripping `TEST_COUNT_REGRESSION`. The round added 14 Node tests without moving the floor. | Ratchet `minimum_tests` to the current count. `design-prototype/tools/test/quality/executable-quality.test.js:28,72` builds its transcript from the baseline value, so update the fixture in the same change and keep the test's own floor independent of the shipped one. |
| IV-05 | Config breadth | 💡 low | IMPL-1 | `pyproject.toml:28` | `extend-exclude = ["docs", ".review-lineage-archive"]` is unanchored, so it matches any directory named `docs` at any depth — measured: a Python fence dropped into `tests/fixtures/skill-behaviour/lifecycle-chain/docs/` is silently skipped by `ruff format --check .`. Zero effect today (that fixture tree carries no Python), but the exclusion is wider than the immutable-artifact rationale that justified it. | Anchor both entries to the repository root (`"/docs"`, `"/.review-lineage-archive"`) and re-run the gate; the count should stay at 90 files. |

## Recommendation

⚠️ **Requires fixes** — 20 of 21 cards verified with independent evidence, one card partial, and
5 findings for the next batch. Nothing here blocks the round: no critical finding, no regression,
every gate green, and the whole-round immutability check passes. The three medium findings are
narrow, mechanical, and each closes a gap the round itself surfaced rather than caused.

The implementation quality is high in the way that matters here: every card that claimed a
revert-check had one that actually reddens, and all 12 mutants I introduced were caught by exactly
the right tests. The impl report's Warnings section was honest — every warning I could check was
accurate, including the one that turned into `IV-01`.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **ADD** (Gotchas, medium): the executable-inventory rule is rooted at `design-prototype/tools/`,
  so a `.js` under `design-prototype/templates/` is outside the ratchet — `proto-tools.js` is the
  live instance. Extends the existing `INVENTORY_UNFLOORED` gotcha rather than duplicating it.
- **No RESOLVED entries to remove:** the round's CLAUDE.md edits already retired the stale
  moved-repo wording, and no existing Known Issue was closed by this verification.

### Pattern Clarifications
- **Version display:** the shared reference requires each citing skill to name a display target,
  but four skills cite it without one. Worth one line in Conventions so the next editor does not
  copy the target-less form (see `IV-01`, IMPL-3).

### New Patterns to Document
- The lint/format blindness of `quality/*.js` is already a gotcha; it should gain the note that the
  directory now holds *shared* code (`evidence-utils.js` required by three checkers), which raises
  the cost of the blind spot (see `IV-02`).

## Suggested Memory Updates

- **feedback — revert-checks must be genuine negative controls.** IMPL-1's recorded counter-probe
  used `ruff format --check --extend-exclude=''`, which cannot disprove the fix because ruff's
  inline `--config` *extends* the file config instead of replacing it; the probe would have printed
  "pass" whether or not the fix existed. The claim held up under a proper isolated two-tree probe,
  but the recorded evidence did not establish it. **Why:** this repository already carries two
  recorded instances of a guard narrower than the rule it protects; a negative control that cannot
  fail is the same failure one layer up, in the evidence rather than the test. **How to apply:**
  when recording a revert-check, verify the control direction actually fails before trusting the
  pass direction — build the negative case in an isolated tree when the tool's own config merging
  could swallow the override.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md`

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-impl-report-20260803-1330.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21}`, IV-01, IV-02, IV-03, IV-04, IV-05
- State: `partial`
- Evidence: `e40c487; 150/150 Python + 83/83 Node; coverage floors 85%/54% enforced; finding_guard check --root . --base da1ef69 ok (68 findings, 47 cards, 43 open); 12/12 independent scratch mutants caught`
- Next: `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md`
