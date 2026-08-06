# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-07 00:15:12
- **Branch:** `main`
- **Commit:** `976bb0c` — `plan: learn-project — 10 findings into 7 cards, and three corrections to the report itself [OP-01..OP-10]`
- **Impl guide:** `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-impl-report-20260806-2305.md`
- **Source reports:** `docs/audits/operator-findings-20260806-2119.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 7.0.0
- **Reasoning tier applied:** this verification ran at **Opus 5**; the effort half is an explicit
  abstention — the launch brief stated no effort value in this turn, and per
  `references/runtime-execution.md` an unreadable tier half is recorded as an abstention rather than
  guessed or read from a settings file. The implementation report records the implementing tiers:
  `high` → **Opus 5** at `xhigh` for IMPL-1 and IMPL-2; `standard` → **Sonnet 5** at `xhigh` for
  IMPL-3; IMPL-4 run by the orchestrator itself. Verification at Opus 5 is at or above every one of
  those and is never `economy`.

**This is not a re-measurement pass.** No verification report exists for this guide — `ls
docs/impl-guides/ | grep 2158` returns only the guide and its implementation report — so Step 2's
per-card walk ran for all four cards and nothing abstained as `not checked`.

**HEAD accounted for.** The brief expected `1f2110e`; HEAD is `976bb0c`. The difference is one later
commit, `976bb0c`, which adds a single new file — an impl-guide for an unrelated `learn-project`
round — and touches nothing this guide plans. The round's own result commit `51b2730` and both round
commits `095335b` and `16d54ff` are ancestors of HEAD. The working tree carries one staged file from
a concurrent session (a verify report on the `…-2039` chain); it is not mine and I did not touch it.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 3 (75%) |
| ⚠️ Partial | 1 (25%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (IMPL-4, counted inside the 3 — operator-gated 7.0.0, not the guide's 6.2.0) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 36 |
| DoD points met | 35 (97%) |
| Tests required | 8 (IMPL-3's six named methods, plus the two stakeholder-loop tests it re-points) |
| Tests existing | 8 (100%) |
| Tests passing | 545 / 545 repository, 200 / 200 Node |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 91), `tools/*` 89% (floor 83) |
| Mutation score (changed files) | N/A — no mutation tooling configured; revert probes are the substitute, and 7 were executed |
| New findings (holistic audit) | 4 |

## Completion score: 87.5%

`(3 * 1.0 + 1 * 0.5) / (4 - 0) * 100`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-1` | verified | `095335b`; DoD 10/10; `grep -cE "git (commit\|push)"` on the template returns **0**, `git config user.name/user.email` gone; `permissions` parses to exactly `contents: read` / `pages: write` / `id-token: write`, and `  contents: read` occurs once; independently re-run `PROBE-V-R1` **match** |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-2` | verified | `095335b`; DoD 11/11; all four DoD greps measured live; the migration citation is confirmed **off** the mandatory path by calling `mandatory_references()` on the file itself; `design` headroom re-measured at exactly **271 B** with `invocation_bytes('design-prototype')`; independently re-run `PROBE-V-R2` **match** on the corrected two-test prediction |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-3` | partial | `16d54ff`; DoD 9/10; the module parses, the six named methods exist, `tests/test_dependency_contract.py` is unedited across `026bd89..HEAD`, `PROBE-V-R3` **match**. **DoD 5 is not established**: the package assertion tests the first path segment of each *declared* entry, so an entry that reaches a forbidden root without naming it passes — `PROBE-V-C` (`assets` → `*`) leaves all 545 green while the assembly step then packages `tools/`, `tools/node_modules`, `research/` and `comments/dump.md`. See `IV-01` |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-4` | verified | `51b2730`; DoD 5/5; `version.txt`, `CHANGELOG.md`'s newest heading and `CLAUDE.md`'s Current-state line all read `7.0.0`, tag `v7.0.0` exists, `AGENTS.md` carries no literal semver; the changelog entry names four facts; `PROBE-V-R4` **match**. Shipped 7.0.0 rather than the guide's 6.2.0 — an operator decision recorded as deviation 1, with the three copies still in agreement and the guarding test green |

---

## Probe results

Executed by me, serialised, in an isolated `git clone --local . "$(mktemp -d)/probe"` at `976bb0c`
— never the shared tree. Symlink integrity was confirmed in the clone before measuring
(`design-prototype/references -> ../references` is a real symlink, not the 13-byte text file a
`core.symlinks=false` worktree would produce). All seven ran through
`python3 tools/probe_runner.py --spec …`, never a hand-written driver; the clone's `git status` was
empty afterwards. `Reddened` is the set difference against each command's own baseline.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V-R1` | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-1` | `design-prototype/templates/prototype-refresh.yml` | `  contents: read` → `  contents: write` | `python3 tools/probe_runner.py --spec specA.json` (`python3 -m unittest tests.test_prototype_refresh_workflow_contract`, ran=6) | match | `test_no_job_grants_write_access_to_repository_contents` |
| `PROBE-V-R2` | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-2` | `design-prototype/SKILL.md` | ` The workflow publishes; it never pushes.` → *(deleted)* | `python3 tools/probe_runner.py --spec specA.json` (`python3 -m unittest tests.test_design_prototype_stakeholder_loop`, ran=14) | match | `test_refresh_workflow_and_skill_documentation_describe_the_same_architecture`, `test_refresh_workflow_publishes_once_from_one_process_and_keeps_full_history` |
| `PROBE-V-R3` | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-3` | `design-prototype/templates/prototype-refresh.yml` | `        run: node tools/refresh.js` → the same line as a block scalar plus `git push` | `python3 tools/probe_runner.py --spec specA.json` (`python3 -m unittest tests.test_prototype_refresh_workflow_contract`, ran=6) | match | `test_no_step_in_any_job_runs_git_commit_or_git_push` |
| `PROBE-V-R4` | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-4` | `version.txt` | `7.0.0` → `6.1.0` | `python3 tools/probe_runner.py --spec specA.json` (`python3 -m unittest tests.test_version_consistency`, ran=7) | match | `test_version_copies_agree_on_the_live_tree` |
| `PROBE-V-A` | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-3` | `design-prototype/SKILL.md` | `not a build step for screens` → `not a build step for screenz` | `python3 tools/probe_runner.py --spec specB.json` (`python3 -m unittest discover -s tests -t .`, ran=545) | green-control | — |
| `PROBE-V-B` | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-1` | `design-prototype/templates/prototype-refresh.yml` | the whole `concurrency:` block → *(deleted)* | `python3 tools/probe_runner.py --spec specB.json` (`python3 -m unittest discover -s tests -t .`, ran=545) | green-control | — |
| `PROBE-V-C` | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-3` | `design-prototype/templates/prototype-refresh.yml` | `            assets` → `            *` | `python3 tools/probe_runner.py --spec specB.json` (`python3 -m unittest discover -s tests -t .`, ran=545) | green-control | — |

**What each green control declares, per `tools/probe_runner.py`'s `green_control` requirement.**
`PROBE-V-A`'s payload is byte-preserving, so the family-maximum budget test cannot move; a green full
suite therefore proves **no** test reads PHASE 9's "not a build step for screens" claim any more.
`PROBE-V-B` green proves nothing asserts the shipped template declares a concurrency group at all.
`PROBE-V-C` green proves the package guard does not catch a wildcard include entry, whose first path
segment is in no forbidden-root set.

The three green controls are **not** reassurance. Each was written to find out whether a claim the
round makes has any guard at all, and each returned the answer that it does not. `PROBE-V-C`'s
consequence was then measured directly rather than inferred — see `IV-01`.

**Beyond the probes, one behavioural measurement.** I extracted the shipped assembly step's `run:`
block and its `PACKAGE_INCLUDE` value straight out of the template with `yaml.safe_load` and ran the
real script against a synthetic prototype root containing `.git/`, `tools/node_modules/`,
`research/dump.json`, `comments/dump.md`, `comments/replies.json`, `docs/internal-notes.md`, an
uppercase `OTHER.FIG`, and a filename with a space. The resulting package contained exactly the
include list and nothing else: `.git`, `tools/`, `tools/node_modules`, `research/` and the
`comments/` dumps were all absent, `OTHER.FIG` was present (so `nocaseglob` works and a `.FIG` is not
silently dropped), and the spaced filename survived. A second run with no use cases, no `.fig` and no
previews succeeded with the optional entries simply skipped; a third with no `index.html` failed
loudly with `index.html did not reach the package; refusing to publish.` The shipped file is correct.

---

## Per-card verification

### IMPL-1 — One process publishes, and it never writes to the branch ✅

**Status:** The template is one publishing chain across two jobs, with repository write gone and an
explicit include list; every DoD bullet measured live against the file.

**DoD checklist:**
- [x] DoD 1 — one process — `build`: `actions/checkout@v4` → `actions/configure-pages@v5` →
      `actions/setup-node@v4` → `npm ci` → `node tools/refresh.js` → `Assemble the published package`
      → `actions/upload-pages-artifact@v3`; `deploy`: `actions/deploy-pages@v4`. No other job
      publishes. `configure-pages` is an addition the guide's step 4 explicitly named.
- [x] DoD 2 — no branch write — `grep -cE "git (commit|push)"` returns **0** (was 2);
      `grep -nE "user\.(name|email)"` returns nothing.
- [x] DoD 3 — minimal permissions — one workflow-level block, `:23-26`, exactly the three keys
      verbatim; `grep -c "^  contents: read$"` returns **1**, so `PROBE-V-R1`'s payload is unambiguous.
- [x] DoD 4 — derived artifacts reach the package at the current SHA — `changelog.json`,
      `usecases.built.json`, `docs/usecases.md`, `docs/usecases` and `preview-*.png` are all include
      entries produced by `refresh.js` in the same job; no commit exists to defer them.
- [x] DoD 5 — no build dependencies — `PACKAGE_INCLUDE` is an include list; `.git`, `tools`,
      `tools/node_modules` and `research` appear in no entry, and the behavioural run above confirms
      the package excludes them. `fetch-depth: 0` present at `:47` with its comment intact.
- [x] DoD 6 — one `.fig` contract — `*.fig` is an include entry; no `actions/upload-artifact`
      anywhere; the file's own comment records the declined retention-window alternative.
- [x] `      - name: Assemble the published package` occurs exactly once.
- [x] The generator step keeps `CHROME_PATH` and gains no new `env:` key;
      `REFRESH_ALLOW_PACKAGE_SCRIPTS` is absent, so `IV-03` of the v11 chain stays open and unclosed.
- [x] Repository suite green — the planned Round 1 exception is gone; 545/545 at HEAD.
- [x] Revert probe specified byte-exactly; re-executed here as `PROBE-V-R1`, match.

**Tests:** Unit ✅ six methods in `tests/test_prototype_refresh_workflow_contract.py`, all passing.
Integration ✅ the template parses to one document with a `jobs` mapping whose steps are lists of
mappings — asserted by `test_the_template_is_parseable_yaml_with_one_trigger_and_named_jobs`, which
also handles PyYAML resolving a bare `on:` to the boolean `True`.

**Edge cases:**
- ✅ No use cases — measured: optional entries skip, the step exits 0.
- ✅ No `.fig` donor — packaging adds no second failure mode; the only hard failure is a missing
  `index.html`, which is a new and correct guard rather than a duplicated one.
- ✅ Pages not enabled — `configure-pages` fails early and by name, which is better than the guide's
  own weaker expectation of leaving it to `deploy-pages`.
- ✅ Fork / protected branch — the `if:` is gone and no replacement guard was introduced.
- ✅ `*.FIG` case sensitivity — `shopt -s nullglob nocaseglob`, measured with an uppercase file.

**Architecture:** ✅ One file, exactly the card's scope. `git show --stat 095335b` confirms no other
card's owned path was touched by this workstream.

**Notes:** The `concurrency` decision was made (`cancel-in-progress: false`) and its reason is stated
in the file, as step 6 required. Nothing asserts it — see `IV-02`.

---

### IMPL-2 — The skill stops claiming three guards deliver one deployment, and tells existing prototypes how to move ✅

**Status:** PHASE 9 states the architecture IMPL-1 shipped, the retired claims are gone, the
migration route exists off the mandatory path, and both byte records reconcile with a live remeasure.

**DoD checklist:**
- [x] DoD 1 — `grep -n "main / root"` returns nothing; PHASE 9 reads
      `# Settings → Pages → Source: GitHub Actions.` and `set the Pages source to GitHub Actions — a
      branch source keeps serving the branch and ignores what the workflow uploads`.
- [x] DoD 2 — `grep -n "three loop guards\|\[skip ci\]\|paths-ignore"` returns nothing. The GOTCHAS
      row is replaced, not deleted: *"The deploy job is green and the published site never changes |
      Pages is still served from a branch, so the uploaded package is not what is served | Settings →
      Pages → Source: GitHub Actions…"*
- [x] DoD 3 — the `.fig` contract is stated and names IMPL-1's route: *"lands at a stable URL beside
      the hub from the same run — never a second commit, never an expiring workflow artifact."*
- [x] DoD 4 — the `:610` bullet's parenthetical now reads *"the changelog, `.fig` and use-case
      document are regenerated inside the deployment that publishes them"*; no bot commit implied.
- [x] DoD 5 — `references/design-prototype-publishing.md` exists (3,950 B) and covers the workflow
      replacement, the repository-settings change **and** the silent-no-op symptom, in that order,
      plus a fourth "confirm the first run" step. `grep -n "migrat"` returns 1 (was 0). The citation
      is conditional: I called `mandatory_references()` on the file's own text and it returns
      `['repo-language-policy.md', 'untrusted-content.md', 'version-display.md']` — the new reference
      is not on the mandatory path.
- [x] The exact sentence `The workflow publishes; it never pushes.` is present at `:412`.
- [x] `test_publishing_instructions_disclose_comment_privacy` green — the four comment-privacy
      sentences survive the rewrite verbatim.
- [x] `python3 tools/skill_payload_budget.py` exits 0; the `TARGET_EXEMPTIONS` figure is 43,774 B and
      `wc -c design-prototype/SKILL.md` is 43,774 — equal, and under the 50,000 B hard cap.
- [x] `test_the_recorded_family_maximum_matches_a_live_remeasure` passes; the `design` rationale
      records the delta (+826 B), its cause (the PHASE 9 rewrite), the 291 B trim taken across four
      passages rather than a re-floor, and the resulting headroom.
- [x] Repository suite green at HEAD.
- [x] Revert probe specified byte-exactly; re-executed as `PROBE-V-R2`.

**Tests:** Unit ✅ — IMPL-3's two stakeholder-loop tests assert the Pages-source instruction, the
exact sentence and the absence of the retired guard names. Integration ✅ — budget and family-ceiling
gates pass on the re-measured tree.

**Edge cases:**
- ✅ The headroom was real and small. I re-measured it independently with
  `invocation_bytes('design-prototype')`: **50,729 B against 51,000 B, 271 B free**, matching the
  implementation report's figure exactly. `on_failure`'s ranking was honoured — the first draft
  breached at 51,020 B and the answer was the trim, not a new ceiling.
- ✅ The citation is conditional by wording (`Only when a prototype already runs the older
  branch-served template, …`), verified by the classifier rather than by eye.
- ✅ `context-budget.json` was held by a sibling round at planning time; the fixture's
  `measured_at_commit` names `026bd89 + working tree` and the sibling's `delivery` entry survives
  untouched, so the two rounds did not overwrite one another.
- ✅ No phases renumbered — `test_new_phases_follow_phase_ten_without_renumbering_it` green.

**Architecture:** ✅ All four owned paths, nothing outside them.

**Notes on the breaking-change claim (the thing I was asked to look at hardest).** The claim holds
and a reader can act on it. `references/design-prototype-publishing.md` step 2 says it in the
operator's own terms: *"Settings → Pages → Source: **GitHub Actions**. This is a repository setting:
**no file in the prototype can carry it**, so it cannot travel with the workflow and cannot be
reviewed in a diff."* The route is ordered, each step is a single action, and the file closes with a
dedicated section on the symptom when step 2 is skipped and the one-click check that distinguishes
it. The same fact is carried in four independent places — the reference, `CHANGELOG.md`'s `### Added`
entry, `CLAUDE.md`'s Current state, and `51b2730`'s own commit message — so a reader arriving from any
of them reaches it.

---

### IMPL-3 — The shipped template gets its first contract test, and the self-push cannot come back ⚠️

**Status:** The module exists, parses the template, and its self-push and permission guards are
proven able to fail. DoD 5's package assertion does not establish what DoD 5 says it establishes.

**DoD checklist:**
- [x] DoD 1 — `yaml.safe_load` in `_data()`, wrapped so a parse failure is a test failure naming
      `WORKFLOW`, applied to every test in the module rather than only the parsing one.
- [x] DoD 2 — `_effective_permission` merges job-level over workflow-level and `_permission_for_scope`
      expands the `write-all` / `read-all` shorthand and lowercases, so `contents: 'write'` and a
      job-level override both fail. `PROBE-V-R1` proves it fires.
- [x] DoD 3 — `test_no_step_in_any_job_runs_git_commit_or_git_push` walks every step of every job and
      regex-matches `\bgit\s+(commit|push)\b` in each `run:`, including block scalars. `PROBE-V-R3`
      proves it fires on a multi-line reintroduction.
- [x] DoD 4 — both Pages actions asserted version-agnostically via `_action_name`, the deploying job's
      `environment` resolved through both the mapping and scalar spellings, and `pages: write` /
      `id-token: write` both required.
- [ ] **DoD 5 — not met.** The bullet says *"no include entry **reaches** `.git`, `tools`,
      `node_modules` or `research`"*; the implementation asserts that no entry **names** one of them
      as its first path segment (`tests/test_prototype_refresh_workflow_contract.py:266-276`). A
      wildcard entry reaches all of them without naming any. Measured, not argued: `PROBE-V-C`
      replaced the `assets` entry with `*` and the full 545-test suite stayed green, and running the
      shipped assembly script with that list against a realistic prototype root produced a package
      containing `tools/refresh.js`, `tools/node_modules`, `research/dump.json` and
      `comments/dump.md`. The card's own edge case anticipated exactly this — *"Assert the effect —
      which paths the package can contain — rather than the shell idiom, or the test pins IMPL-1's
      implementation choice instead of the operator's rule."* The second half of the bullet (`.fig`,
      `changelog.json` and the use-case outputs are named) **is** met. See `IV-01`.
- [x] DoD 6 — `test_refresh_workflow_and_skill_documentation_describe_the_same_architecture` holds
      three paired facts, each read structurally off the template and textually off PHASE 9.
- [x] The old `test_refresh_workflow_keeps_all_loop_guards_and_full_history` no longer exists under
      that name, and no assertion it made that IMPL-1 falsified survives.
- [x] `tests/test_dependency_contract.py` green and unedited — `git diff --stat 026bd89..HEAD --
      tests/test_dependency_contract.py` is empty. `project.dependencies` is still the single
      `markdown-it-py>=3,<5`; `pyyaml==6.0.3` sits in the `dev` extra beside `ruff`, `mypy` and
      `coverage`. The boundary the guide made the marker of this decision is intact.
- [x] Full repository suite green with the new module; `ruff format --check` and `ruff check` clean.
- [x] Revert probe specified byte-exactly; re-executed as `PROBE-V-R3`, match.

**Tests:** Unit ✅ 6/6 exist and pass. Integration ✅ the full suite is green with both the rewritten
stakeholder-loop assertion and the new module. The card's test scenario asking each assertion to fail
on a hand-mutated copy held in the test's own temp directory was **not** implemented that way — the
module reads only the live file. That is a defensible substitution: the integrator's probes cover
three of the six assertions, which is stronger evidence than a self-authored fixture. It is not
counted as a DoD miss, because it is a "Test scenarios" line and not a DoD bullet. It is, however,
why DoD 5's gap survived to here: the one assertion nobody probed is the one that cannot fail.

**Edge cases:**
- ✅ A skipped test is not a guard — `import yaml` is at module level with no `try`/`skipUnless`, so
  a missing `pyyaml` collapses the module rather than silently passing.
- ✅ `mypy` reads only `tools` and `references/finding_guard.py`; `ruff` sweeps the new module and is
  clean.
- ⚠️ **The include list may be expressed several ways** — `_declared_include_entries` correctly
  identifies the list by *shape* (a sequence or multi-line string in any step's `env`), not by
  today's variable name, which is the right half of this edge case. The other half — assert the
  effect rather than the idiom — is the gap in `IV-01`.
- ✅ No action-version majors are asserted.

**Architecture:** ✅ Three owned paths, nothing outside them.

**Notes on the re-point (the thing I was asked to look at hardest).** The repair re-pointed the test
rather than deleting the invariant, and I confirmed both halves. I checked out `095335b` in the
isolated clone and ran the suite: **538 tests, 6 failures, and all six are subTests of the single
test `test_refresh_workflow_keeps_all_loop_guards_and_full_history`** — so the report's "exactly one
test" and its "538 with 6 failures" are both accurate and describe the same thing. IMPL-3 then kept
`fetch-depth: 0` asserted **present** and flipped `contents: write`, `[skip ci]`, `paths-ignore` and
the bot commit message to asserted **absent**, and flipped PHASE 9's `Keep its three loop guards
intact` to absent while keeping `There are two valid changelog orders.` present. That is a re-point,
not a deletion. Two assertions the old test held were nevertheless dropped without replacement, and
neither was made false by IMPL-1 — see `IV-02`.

---

### IMPL-4 — The version bump says what was repaired ✅ 🔀

**Status:** Implemented, at 7.0.0 rather than the guide's 6.2.0 — an operator decision at the version
gate, recorded as deviation 1 and independently sound.

**DoD checklist:**
- [x] `version.txt` = `7.0.0`; `CHANGELOG.md`'s newest heading = `## [7.0.0] - 2026-08-06`;
      `CLAUDE.md` Current state = `- Version: `7.0.0`.`; `tests/test_version_consistency.py` green,
      and `PROBE-V-R4` proves that guard can fail. Tag `v7.0.0` exists.
- [x] `AGENTS.md` carries no literal semver — grepped, zero matches.
- [x] The changelog entry names four facts, each in its own bullet: the architecture repair (with
      `bc1f901` named as the introducing commit), the permission reduction, the `.fig` route, and the
      migration reference.
- [x] IMPL-1, IMPL-2 and IMPL-3 all landed before this card, and the suite was green — `git log`
      confirms `51b2730` follows `095335b` and `16d54ff`, and the card is therefore not `blocked`.
- [x] Revert probe specified byte-exactly; re-executed as `PROBE-V-R4`, match.

**On the number.** The guide's DoD names `6.2.0` literally. Shipping `7.0.0` is a **🔀 implemented
differently**, not a miss: the substance of the bullet — three copies in agreement, guarded by a test
that can fail — holds, and the change of number is an operator decision the implementation report
records with its reason and its precedent (6.0.0, marked breaking for requiring a manual install
step). The reason is also independently correct. Migration requires a repository setting no file can
carry, and the failure mode of skipping it is a silent no-op rather than an error, which is the
strongest form of breaking: the operator gets no signal at all.

**Architecture:** ✅ Three shared files, orchestrator-only, as the card required.

---

## Holistic audit

### Consistency across cards — ✅

The four cards touch four disjoint file sets and `git show --stat` on each of the three commits
confirms no path was written by two cards. The one cross-card risk the guide named explicitly — that
`OP-01` and `OP-03` are cited on both IMPL-1 and IMPL-2, so an optimistic union could close a finding
on half its substance — is mitigated exactly as planned: IMPL-3's
`test_refresh_workflow_and_skill_documentation_describe_the_same_architecture` reads both artifacts
and fails if either half moves without the other. `PROBE-V-R2` proves that pairing guard fires.

### Regressions — ✅

545/545 repository (baseline 538, +7), 200/200 Node, both re-run by me at HEAD. No number went down.
Full gate block re-run: `finding_guard.py check --root . --base HEAD` → `ok (461 findings, 241 cards,
219 open); compared 403 of 403 artifacts against the base`; `skill_payload_budget.py` exit 0;
`ruff format --check` 109 files formatted; `ruff check` all passed; `mypy` no issues in 4 source
files; `shellcheck --severity=error` clean; `check-npm-audit.js` accepted 0 advisory paths with 0
approved exceptions; `npm run test:coverage` passed at 200 tests; `format:check` and `lint` clean.
Coverage: `references/finding_guard.py` 93% (floor 91), `tools/*` 89% (floor 83).

No card an earlier committed verification report marked `verified` was downgraded here — there is no
earlier verification report for this guide, so no `IV-nn` downgrade row is owed. `IMPL-3` moves from
the implementation report's `implemented` to `partial`, which is a first independent measurement, not
a regression of a verified outcome.

### Missed aspects — ⚠️

All five source findings' expected effects were re-read against the current tree and all five moved:
`OP-01`'s grep is 0 (was 2) and the skill's three-guard claim is gone; `OP-02`'s permission block is
the three-key form and the Pages actions and `environment:` now exist (was 0 occurrences); `OP-03`'s
`.fig` has a stated route in both artifacts; `OP-04` now has a test that parses the YAML (was 0);
`OP-05`'s `grep -n "migrat"` returns 1 (was 0).

What the round did *not* close, correctly: `IV-03` of the v11 chain, asking for
`REFRESH_ALLOW_PACKAGE_SCRIPTS: '1'` in the regenerate step, remains open and unplanned, and IMPL-1
respected the DoD bullet forbidding it. The regenerate step's `env:` holds `CHROME_PATH` and nothing
else.

The ⚠️ is `IV-01`: the operator's point 5 — *"build dependencies, above all `tools/node_modules`,
never in the package"* — is satisfied by the shipped file but not secured by the guard the round
built for it.

### Implementation cleanliness — ⚠️

No debug or WIP code, no commented-out blocks, no unreferenced TODOs in the round's diff. The
template's comments are substantive teaching text, which is the point of the file. Documentation was
updated in all the right places (`CHANGELOG.md`, `CLAUDE.md`, PHASE 9, the new reference). Deviation 2
— repairing the reference-selection guard in `tests/test_design_prototype_scaffold_contract.py` and
its Node twin — is real and is an improvement I verified by reading the diff: both twins moved from
"exactly one `design-prototype-*.md` is cited" (a ban on ever adding a second) to "exactly one cited
reference documents the inline-discussion module" (selection by role), so a sibling is addable and a
genuine duplicate still fails. It landed inside `095335b`, which is why the Round 1 red set was one
test rather than six.

The ⚠️ is `IV-03`: `CLAUDE.md`'s own record of the `design-prototype/SKILL.md` exemption figure is
4,195 B stale.

### Quality metrics — ✅

Branch coverage re-measured, not taken from the report: 93% and 89% against floors of 91 and 83. No
new module scored low — `tests/` is not on the coverage include list, and the round added no
production code outside the template (which is data, not executed here).

### Security & performance of new code — ✅ with one guard gap

The security-relevant part of this round is the package boundary, and I verified it by execution
rather than by reading. The shipped list cannot publish `.git`, `tools/`, `tools/node_modules`,
`research/` or the `comments/` dumps — measured. `comments.config*.json` matches only the two
root-level config files the published comment layer needs (`comments.config.json` and
`comments.config.schema.json`, both documented as required at the published URL for OAuth); a shell
glob's `*` never crosses `/`, so it cannot reach anything inside `comments/`. Permissions are reduced
from repository write to `contents: read` plus the two Pages scopes, and no job overrides them. The
assembly loop is bounded by the include list and has no network or retry behaviour.

The gap is in the guard, not the artifact: see `IV-01`.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | DoD gap | ⚠️ med. | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-3` | `tests/test_prototype_refresh_workflow_contract.py:266-276` | The package guard tests the first path segment of each *declared* include entry, so an entry that **reaches** a forbidden root without **naming** it passes. `PROBE-V-C` replaced `assets` with `*` and all 545 tests stayed green; running the shipped assembly script with that list packaged `tools/refresh.js`, `tools/node_modules`, `research/dump.json` and `comments/dump.md` — the last carrying reviewer names and email addresses. The guard was derived from the file that happens to be correct, which is CLAUDE.md's recorded failure shape 3 | Assert the **effect**: resolve each include entry against a fixture prototype root containing `.git/`, `tools/node_modules/`, `research/` and `comments/`, run the shipped assembly step's own logic, and fail if any forbidden path lands in the package. That also covers `..` traversal and a bare `.`, which the segment check misses for the same reason |
| IV-02 | Lost coverage | 💡 low | holistic | `tests/test_design_prototype_stakeholder_loop.py:361-386`, `design-prototype/templates/prototype-refresh.yml:28-35` | The re-point dropped two assertions the retired test held that IMPL-1 did **not** falsify. PHASE 9's `The workflow is **not a build step for screens**` claim is now read by no test (`PROBE-V-A`, byte-preserving, 545 green), and nothing asserts the template declares a `concurrency:` group at all (`PROBE-V-B`, whole block deleted, 545 green) — even though IMPL-1's step 6 required the file to carry a stated concurrency decision | Add both back to `test_refresh_workflow_publishes_once_from_one_process_and_keeps_full_history`: `assertIn` on the not-a-build-step sentence, and a parse-level assertion that `concurrency` names a group with `cancel-in-progress: false` |
| IV-03 | Stale record | 💡 low | holistic | `CLAUDE.md:208` | `CLAUDE.md`'s Quality-gates paragraph records the `design-prototype/SKILL.md` `TARGET_EXEMPTIONS` figure as **39,579 B**; the live measurement and the tool's own recorded figure are both **43,774 B** — 4,195 B apart. `tools/skill_payload_budget.py` fails when *its* entry goes stale, but nothing reads the copy in `CLAUDE.md`, so that copy has drifted across at least four rounds. It was already stale at `2dccb09`, before this round, and this round moved the real number further | Either update the figure and add it to the staleness check the tool already performs on its own entry, or delete the number from `CLAUDE.md` and cite `tools/skill_payload_budget.py` as the one home — the second is cheaper and removes the class of defect |
| IV-04 | Process gap | 💡 low | holistic | `start-impl/SKILL.md:178`, `references/review-lifecycle.md:163`, `tools/probe_runner.py` | A probe's predicted reddened set is fixed when the card is written and is never re-derived against the tree at execution time. Neither publisher of the spec obligation mentions re-checking a prediction (`grep -n "predicted" start-impl/SKILL.md` returns one line, about writing it), and `probe_runner.py` validates the payload against the artifact but treats the prediction as authoritative. Measured: `PROBE-R2` was specified in Round 1 and executed in Round 3, and a guard IMPL-3 added in the intervening round made it incomplete — recorded as `mismatch` on a probe that was working correctly. I re-ran it with the corrected two-test prediction (`PROBE-V-R2`) and it matched, confirming the implementation report's reading | Give the integrator an explicit re-derivation step: before executing a spec written in an earlier round, re-read the predicted set against the tree as it stands and record any addition as an amendment rather than a mismatch. Alternatively, have `probe_runner.py` report an extra reddened test as `mismatch (prediction incomplete)` distinct from a missing predicted one, so the two are not the same verdict |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-01` | whether `tests/test_prototype_refresh_workflow_contract.py` can fail on an include entry that reaches a forbidden root without naming it | apply `PROBE-V-C` (`            assets` → `            *` in the template) and run `python3 -m unittest discover -s tests -t .`; separately, run the shipped assembly step against a prototype root containing `tools/node_modules/`, `research/` and `comments/` | 545/545 green under the mutation, and the resulting package contains `tools/refresh.js`, `tools/node_modules`, `research/dump.json` and `comments/dump.md` |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-02` | whether any test reads PHASE 9's `not a build step for screens` claim, or the template's `concurrency:` block | apply `PROBE-V-A` (byte-preserving `screens` → `screenz`) and `PROBE-V-B` (delete the whole `concurrency:` block), running `python3 -m unittest discover -s tests -t .` after each | both green controls at 545/545 — neither claim is read by any assertion |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-03` | the byte figure `CLAUDE.md` records for the `design-prototype/SKILL.md` target exemption, against the live measurement | `grep -n "design-prototype/SKILL.md\` (" CLAUDE.md` and `wc -c design-prototype/SKILL.md` | `CLAUDE.md:208` says **39,579 B**; the file is **43,774 B** and `tools/skill_payload_budget.py` records 43,774 B — a 4,195 B divergence no test reads |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-04` | whether any publisher of the probe contract obligates re-deriving a predicted reddened set at execution time | `grep -n "predicted" start-impl/SKILL.md references/review-lifecycle.md tools/probe_runner.py` | one line in each of the two skill/reference files, both about *writing* the prediction; `probe_runner.py` names no re-derivation at all, and the round's own `PROBE-R2` is the measured casualty |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Recommendation

⚠️ **Requires fixes** — 4 findings to address, one medium and three low. The round's headline work is
sound: the publishing architecture is replaced correctly, the shipped file is measurably safe, the
skill text matches it, the migration route is complete and actionable, and the version bump is
honest about being breaking. Three of four cards verify cleanly and the fourth misses one DoD bullet
on a guard that is the security-relevant part of the round. Run
`/impl-guide docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md`
to generate fix cards.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **RESOLVED and removable:** nothing in Known Issues named this template; the Current-state entry
  `51b2730` added is accurate as written.
- **ADD:** the `IV-03` divergence is itself an argument against keeping a measured byte figure in
  `CLAUDE.md` at all when a tool already records and staleness-checks it.

### Pattern Clarifications
- **Gotchas → "Derive a regression guard from the invariant":** the eighth measured shape belongs
  beside the seven already listed — *a guard that reads what a declaration **says** rather than what
  it **resolves to***. A sweep over declared entries is not a sweep over reachable paths; a glob, a
  `..` segment or a bare `.` all defeat a first-segment check while satisfying it.

### New Patterns to Document
- **Artifact-based Pages publishing with an explicit include list** is now the shipped pattern for
  every generated prototype, and the include list — not an exclude list — is the rule. Worth one line
  in the design-prototype boundary section, because the next reviewer of that file needs to know the
  exclusion is by construction.

## Suggested Memory Updates

Nothing personal or preference-shaped surfaced that is not already recorded. The operator's
version-gate decision (major, on the 6.0.0 precedent, because migration needs a repository setting no
file can carry) is a good instance of an existing recorded preference rather than a new one.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md`, `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-impl-report-20260806-2305.md`
- Scope: `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-1`, `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-2`, `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-3`, `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md#IMPL-4`, IV-01, IV-02, IV-03, IV-04
- State: `partial`
- Evidence: `976bb0c` — `python3 -m unittest discover -s tests -t .` 545/545; `cd design-prototype/tools && npm test` 200/200; `python3 references/finding_guard.py check --root . --base HEAD` ok (219 open); full gate block re-run green; 7 probes executed in an isolated `git clone --local`, 4 match and 3 declared green controls that each returned an unguarded claim; the shipped assembly step executed against a synthetic prototype root and its package contents enumerated
- Next: `/impl-guide docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md`
