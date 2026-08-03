# Implementation Guide — closing the whole remaining v10 backlog

**Source reports:**
- `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md` (IV-01..IV-05)
- `docs/audits/code-review-report-v10.md` (CR-06 reopened by a `partial` outcome; CR-25..CR-45)
- `docs/audits/operator-findings-20260803-1413.md` (OP-01, tier-ordered rounds)
- `docs/audits/operator-findings-20260803-1410.md` (OP-01, the superseded predecessor)
- `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md` (IV-01)
- `docs/audits/operator-findings-20260803-1424.md` (OP-01..OP-04, minted in this run for four
  identity-less warnings in `…-impl-report-20260803-1330.md`)

**Generated:** 2026-08-03 14:30
**Severity filter:** `low` — everything open. The 21 lows were triaged one by one; five are
rejected outright with reasons in **Triage decisions** below.
**Toolkit version:** 5.6.0
**Base commit:** `3413e00`

## Scope of this guide

`python3 references/finding_guard.py open --root .` returned 30 open refs across five artifacts
before this run; minting `operator-findings-20260803-1424.md` took it to 34. This guide plans 27
cards covering 29 of those refs. Five refs stay open by explicit rejection, and the guide names
each rejection and its reasoning rather than letting it disappear into a severity filter.

**Identifier collisions matter here.** `IV-01` exists in two different verification reports and
`OP-01` in four different operator reports. Every `**Source:**` line and the Handoff Scope carry
the full `path#ID`; a bare ID would silently bind the wrong finding.

**Two cards deliberately cite two still-open occurrences of one gap.** IMPL-24 cites both the
`IV-01` that measured the four target-less citations and `CR-06`, which the `partial` outcome
reopened. IMPL-25 cites both `OP-01` rows — the 1413 finding and its 1410 predecessor, whose Fix
column was weaker on one point. Either card citing only one ref would leave the other half open
forever, because a later verification can only close what a card claims.

---

## Triage decisions on CR-25..CR-45

Each low was judged on its own. Sixteen became cards; five did not.

| Finding | Verdict | Reasoning |
|---|---|---|
| CR-25 decode errors | **card** (IMPL-1) | A raw traceback that never names the file is unactionable in an agent loop and invites "fix the tool". ~8 lines. |
| CR-26 subprocess bound | **card** (IMPL-2) | The last unbounded external call in the toolkit; a wedged git holds a CI job to its limit. One keyword argument. |
| CR-27 pin actions to SHAs | **rejected** | All three actions are GitHub-owned first-party and the workflow token is `contents: read`. Pinning trades a near-zero risk reduction for a permanent manual-bump tax (or a Dependabot config this repository does not otherwise need). Re-open it the moment a third-party action enters the workflow or the token gains a write scope — that trigger, not the practice in the abstract, is what should decide. |
| CR-28 stale approvals | **card** (IMPL-18) | The named entry (`references/lineage-v4.py`) is already gone from the allowlist — re-measured. What remains is real: `Bash(git push*)` pre-approves an action the repository's own instructions say requires an explicit ask. |
| CR-29 shell quoting | **card** (IMPL-5) | One character pair, its twin in `setup.sh` already quoted, deliberately left open last round. Leaving it costs more attention than fixing it. |
| CR-30 crafted-input quadratic | **rejected** | 5.8 s at an 885 KB table row against 0.08 s on a 4.3 MB real corpus. The corpus is this repository's own committed documents — there is no adversary supplying the input, and the finding itself says "if ever needed". Rewriting the masking loop touches the parser's hottest path for a threat model that does not exist here. |
| CR-31 CI double-run | **card** (IMPL-13) | Framed as the `concurrency` group rather than the PR double-run: this repository pushes several commits per round, and cancelling superseded runs is the part that actually pays. |
| CR-32 downgrade licensing | **card** (IMPL-16) | A bare `IMPL-1` row licensing downgrades in two different guides is the same silent-licensing class `_silent_downgrades` was written to close, one instance short. |
| CR-33 frontmatter checks | **card** (IMPL-6) | A linter that passes on a body line is a false PASS — the silent-loss class, in the advisory tier. `frontmatter_value` already exists to reuse. |
| CR-34 type strictness | **card** (IMPL-17) | Verified live: `mypy --strict` passes clean today on the current `files` list. An unclaimed free ratchet is exactly the thing that stops being free later. |
| CR-35 install atomicity | **rejected** | The race needs two concurrent `install.sh` runs, which nobody performs, and the window is a single `rm`/`ln` pair on a local filesystem. The finding's own alternative ("accept and note") buys nothing either — `install.sh` already prints every action it takes. |
| CR-36 severity mapping | **card** (IMPL-23) | `conversion-review` and `legal-review` are shipped skills whose reports feed this very skill, and `/impl-guide <report> critical` has no defined meaning for them. A documented gap in an argument users can pass today. |
| CR-37 language policy | **card** (IMPL-7) | Small, but the alternative is that every future review re-detects it. The card names exact lines so the Polish *user-facing output* — which is correct product copy — is not touched. |
| CR-38 eval realism | **card** (IMPL-20) | Scoped down: IMPL-13 already closed the strongest half (the all-skills sweep replaced the curated forbidden lists). What remains is the written escalation trigger plus a bounded set of paraphrase briefs. |
| CR-39 stale figures | **card** (IMPL-14, minimal) | Honest note: IMPL-9 carried the substance — every recorded figure was independently re-measured as exact and the review rationale now describes the undercount as fixed. The card exists so the ref can be closed rather than staying open forever, and so the one live sub-decision (the impl-guide over-count) is recorded rather than implied. |
| CR-40 scope precedence | **card** (IMPL-3) | The documentation half only. Erroring on multi-role artifacts is machinery, and this repository adds machinery only after a measured failure — there is none. |
| CR-41 self duplication | **rejected** | Two occurrences, not three. IMPL-21 deliberately left every 2-occurrence duplication standing under the repository's own Rule of Three; CR-41 is that class. Reusing the properties also means constructing an `Analysis` before `analyze()` can populate it — real churn in the guard's core for a cosmetic gain. |
| CR-42 test helpers | **card** (IMPL-27) | Rule of Three explicitly met (`load_guard()` ×3, plus repeated section-extraction and git-init helpers). The repository's own rule decides this one. |
| CR-43 changelog size | **rejected** | The finding says "purely a size observation". 146 KB is not a problem, and splitting the file makes history two places to search instead of one. |
| CR-44 hardcoded endpoint | **card** (IMPL-8) | The single-definition half is delivered (`lib.sh`, IMPL-21). The residue is real but small: `MCP_REMOTE_SCRIPT` was moved verbatim although dead, and the env-override half needs recording as a deliberate no-op rather than a pending idea. |
| CR-45 pin asymmetry | **card** (IMPL-12) | Node is exact-pinned, Python floats; a ruff patch can redden CI with no repository change, and this repository has already been bitten once by an external change (the npm advisory). |

Rejected refs stay open in `docs/audits/code-review-report-v10.md`. They are absent from this
guide's Handoff Scope on purpose — Scope claims what cards cover, and a rejection is not coverage.

---

## Workstream A — Integrity guard: operability and parse contract

Files owned: `references/finding_guard.py`, `tests/test_finding_guard.py`.

### IMPL-1: Name the file when an artifact cannot be decoded

**Source:** `docs/audits/code-review-report-v10.md#CR-25`
**Severity/Priority:** 💡 low
**Workstream:** A — Integrity guard
**Reasoning tier:** economy

#### Context
`parse_artifact` reads each discovered document directly. A non-UTF-8 or unreadable file raises out
of the read with a traceback that names no path, so an agent running the gate sees a tool crash
rather than a bad input. It fails closed, which is right; it fails unactionably, which is not.

#### What to do
1. Wrap the per-file read in `parse_artifact` (or its immediate caller) so `UnicodeDecodeError` and
   `OSError` become a normal error line naming the path and the reason.
2. Route it through the same error channel `_discover` already uses for the symlinked-artifact
   refusal — that is the established pattern in this module.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] A scratch repo containing a `docs/audits/*.md` with invalid UTF-8 bytes makes `check` exit
      non-zero with `ERROR`-style output naming that exact path, and no traceback
- [ ] The same holds for `open`
- [ ] Reverting the wrapper reddens the new test and nothing else
- [ ] Full Python gates green

#### Edge cases
- A file that disappears between discovery and read — same channel, same shape.
- The error must not swallow a genuine programming bug: catch the two named exception types, not
  bare `Exception`.

#### Test scenarios
- **Unit:** scratch-repo CLI fixture in the style of the existing `--root` validation tests.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2 (shares the error channel this card establishes)

---

### IMPL-2: Bound the git subprocess calls

**Source:** `docs/audits/code-review-report-v10.md#CR-26`
**Severity/Priority:** 💡 low
**Workstream:** A — Integrity guard
**Reasoning tier:** economy

#### Context
`_git` at `references/finding_guard.py:429` calls `subprocess.run` with no `timeout`. It is the only
unbounded external call left in the toolkit; a wedged git process holds a CI job until the job
limit rather than failing with a diagnosis.

#### What to do
1. Pass `timeout=60` to the `subprocess.run` call.
2. Map `subprocess.TimeoutExpired` onto the error channel IMPL-1 establishes, naming the git
   subcommand that timed out.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] A stubbed slow git (monkeypatched `subprocess.run` or a fake `git` on `PATH`) makes `check`
      exit non-zero with an error naming the timed-out subcommand, within the timeout
- [ ] All existing git-backed tests still pass unchanged
- [ ] Full Python gates green

#### Edge cases
- The timeout applies per call, not per run — a repository with many artifacts must not accumulate
  a global budget.

#### Test scenarios
- **Unit:** one test with an injected slow subprocess; assert message and exit code.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

---

### IMPL-3: Write down the single-role artifact assumption

**Source:** `docs/audits/code-review-report-v10.md#CR-40`
**Severity/Priority:** 💡 low
**Workstream:** A — Integrity guard
**Reasoning tier:** economy

#### Context
`_validate_scope` picks `expected_refs` as the first non-empty of card sources, results,
verifications, projections. An artifact mixing two roles would have its later tables exempt from
Scope validation. Unreachable through any documented template, and unenforced — so the honest fix
is a written constraint, not a new check.

#### What to do
1. Add to `_validate_scope`'s docstring: the precedence chain assumes one role per artifact, name
   what the exemption would be if that assumption broke, and state that erroring on multi-role
   artifacts is deliberately not implemented because no such artifact has been measured.

Follow the pattern in `_silent_downgrades`' docstring, which already reasons this way about
what it deliberately does not accept.

#### Scope
- Files: `references/finding_guard.py`

#### Definition of Done
- [ ] The docstring states the assumption, the consequence if violated, and why no check was added
- [ ] `ruff format --check`, `ruff check`, `mypy` clean; no behaviour change

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Pin the one-token fence-opener rule with its own test

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md#IV-01`
**Severity/Priority:** 💡 low
**Workstream:** A — Integrity guard
**Reasoning tier:** economy

#### Context
The fence-opener rule (marker plus at most one info token) is load-bearing: a looser opener disarms
the live v10 guide's Handoff. Today its only guard is this repository's committed corpus — an
incidental property. `finding_guard.py` ships as a portable reference and runs against other
repositories where no wrapped-prose backtick line exists, so a loosening would be silent there.
This is the recorded narrow-guard class: a guard derived from the files that happen to be correct.

#### What to do
1. Add one unit fixture beside the five existing fence tests. The source finding names a ready
   template — the **F6 shape** described in that verification report: a document with a column-0
   wrapped prose line starting with a backtick run followed by more words, then real `## Findings`
   and `## Handoff` sections.
2. Assert the state parses: findings present, artifact active.

#### Scope
- Files: `tests/test_finding_guard.py`

#### Definition of Done
- [ ] The new test passes on the shipped `FENCE` rule
- [ ] The naive any-rest opener mutant (`FENCE` accepting arbitrary trailing text) reddens **this
      test specifically**, verified in a scratch copy — that is the whole point of the card
- [ ] Full Python suite green

#### Edge cases
- The fixture must not depend on this repository's own documents; build it in the test's temp tree.

#### Test scenarios
- **Unit:** the F6 document; parse and assert findings + active.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream B — Shell setup, vault linter, repository language

Files owned: `brain-memory/setup/doctor.sh`, `brain-memory/setup/setup.sh`,
`brain-memory/setup/lib.sh`, `references/review-areas.md`, `references/quality-feedback-loop.md`,
`tests/test_brain_memory_contract.py`.

### IMPL-5: Quote `$bin` in the doctor's Codex MCP probe

**Source:** `docs/audits/code-review-report-v10.md#CR-29`
**Severity/Priority:** 💡 low
**Workstream:** B — Shell setup
**Reasoning tier:** economy

#### Context
`brain-memory/setup/doctor.sh:303` runs `$(​$bin mcp get …)` unquoted while its twin at
`setup.sh:340` is quoted. A `BRAIN_MEMORY_CODEX_BIN` containing a space word-splits into a wrong
diagnosis, and ShellCheck at `--severity=error` does not see it.

#### What to do
1. Quote it, matching the `setup.sh` form.
2. Sweep the two scripts for any remaining unquoted expansion of the same variable.

#### Scope
- Files: `brain-memory/setup/doctor.sh`

#### Definition of Done
- [ ] `doctor.sh` and `setup.sh` use the identical quoted form
- [ ] `shellcheck --severity=error` green; existing doctor tests green

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: Constrain the required-field checks to the frontmatter block

**Source:** `docs/audits/code-review-report-v10.md#CR-33`
**Severity/Priority:** 💡 low
**Workstream:** B — Shell setup
**Reasoning tier:** economy

#### Context
`doctor.sh` validates `BASE_REQUIRED_FIELDS` with greps over the whole note, so a body line reading
`outcome: done` yields a PASS for a session note whose frontmatter has no `outcome` field. The
helper that does this correctly already exists — `frontmatter_value` (`doctor.sh:146`) reads a
single field from the frontmatter block only.

#### What to do
1. Make the required-field loop consult the frontmatter block, reusing `frontmatter_value` or the
   same first-`---`…`---` extraction it uses. Keep the failure message shape unchanged.

#### Scope
- Files: `brain-memory/setup/doctor.sh`, `tests/test_brain_memory_contract.py`

#### Definition of Done
- [ ] A fixture note whose frontmatter omits a required field but whose body contains the same
      `key: value` line **fails** the linter, naming the field
- [ ] A note with the field genuinely in frontmatter still passes
- [ ] Reverting the change reddens the new negative test
- [ ] The existing doctor tests stay green; ShellCheck clean

#### Edge cases
- A note with no frontmatter at all must keep whatever behaviour it has today — do not turn a
  missing-frontmatter note into a different error class.

#### Test scenarios
- **Unit:** the two fixture notes above, in the existing doctor-test style.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-7: Close the repository-language leaks

**Source:** `docs/audits/code-review-report-v10.md#CR-37`
**Severity/Priority:** 💡 low
**Workstream:** B — Shell setup
**Reasoning tier:** economy

#### Context
CLAUDE.md's convention is that skill instructions and repository-facing artifacts are English while
product copy may use its product language. Two leaks remain against that rule: Polish "brak" in
`references/review-areas.md:139,149` (English reference prose), and Polish maintainer **comments**
in the setup scripts.

#### What to do
1. Translate the two "brak" occurrences in `references/review-areas.md`. Re-measure the file first:
   the source finding counted five and named `references/quality-feedback-loop.md`; a fresh grep
   finds two, and none in `quality-feedback-loop.md`. Fix what is there, and record the delta.
2. Translate the Polish **comments** in `brain-memory/setup/doctor.sh` (`:119`, `:122`, `:146`,
   `:258`) and `brain-memory/setup/setup.sh` (`:397-398`).

**Do not touch** any Polish string that reaches the user: `die`/`note`/`fail` messages, and the
`## Wspólna pamięć operacyjna` block at `setup.sh:173`, which is the Polish memory section written
into the user's CLAUDE.md. That is product copy in the product's language and is correct as-is.

#### Scope
- Files: `references/review-areas.md`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/setup.sh`

#### Definition of Done
- [ ] Zero Polish tokens in comment or English-reference positions in the named files
- [ ] Every user-facing Polish string is byte-identical to before — verify with a diff restricted to
      quoted strings
- [ ] Doctor tests, setup contract tests, ShellCheck, payload budget all green
- [ ] The measured delta against the finding's "five occurrences" is recorded in the impl report

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-8: Retire the dead MCP constant and settle the env-override question

**Source:** `docs/audits/code-review-report-v10.md#CR-44`
**Severity/Priority:** 💡 low
**Workstream:** B — Shell setup
**Reasoning tier:** economy

#### Context
CR-44's recommendation was "the CR-24 `lib.sh` gives a single definition point; add env overrides
only if a second deployment appears". The single definition point exists (`lib.sh:14-18`, IMPL-21).
Two residues: `MCP_REMOTE_SCRIPT` was moved verbatim although the previous round recorded it as
dead, and the env-override half sits as an open idea rather than a decision.

#### What to do
1. Confirm `MCP_REMOTE_SCRIPT` has no reader (`setup.sh`, `doctor.sh`, `uninstall.sh`, tests) and
   delete it.
2. Add one comment line above the remaining constants stating that they are a single-deployment
   personal bootstrap and that env overrides arrive when a second deployment does — so the next
   editor sees a decision, not an omission.

#### Scope
- Files: `brain-memory/setup/lib.sh`

#### Definition of Done
- [ ] `grep -rn MCP_REMOTE_SCRIPT` returns only `docs/` history and the CHANGELOG entry
- [ ] Setup contract tests, doctor tests, ShellCheck green
- [ ] A `doctor.sh` run against a fixture home produces byte-identical output to before

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream C — Node quality gates that ship blind

Files owned: `design-prototype/tools/package.json`,
`design-prototype/tools/quality/executable-quality-baseline.json`,
`design-prototype/tools/test/quality/executable-quality.test.js`.

### IMPL-9: Put `quality/*.js` inside the shipped lint and format gates

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md#IV-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Node quality gates
**Reasoning tier:** economy

#### Context
The npm `lint`, `format` and `format:check` globs cover `*.js` and `test/**/*.js` but not
`quality/*.js`. IMPL-21 moved shared digest/path helpers into `quality/evidence-utils.js`, now
required by three checkers, so the most-shared new code of that round sits outside both gates. The
directory is clean today only because someone ran `npx eslint`/`npx prettier` by hand.

#### What to do
1. Add `"quality/*.js"` to the three globs in `design-prototype/tools/package.json`.
2. Run both gates; expect zero diff, because the directory already passes.

#### Scope
- Files: `design-prototype/tools/package.json`

#### Definition of Done
- [ ] `npm run lint` and `npm run format:check` both include `quality/` — proven by introducing a
      scratch formatting violation in `quality/evidence-utils.js` and watching `format:check` fail,
      then reverting it
- [ ] Both gates green on the unmodified tree with **no source file reformatted**
- [ ] CLAUDE.md's gotcha about the lint/format blindness of `quality/*.js` is removed, since it
      stops being true

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-10: Ratchet the Node test-count floor to reality

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md#IV-04`
**Severity/Priority:** 💡 low
**Workstream:** C — Node quality gates
**Reasoning tier:** economy

#### Context
`node.minimum_tests` is 52 while the suite runs 83 — a 31-test window in which tests could be
deleted without tripping `TEST_COUNT_REGRESSION`. The previous round added 14 tests and left the
floor where it was.

#### What to do
1. Set `minimum_tests` to the current measured count.
2. `design-prototype/tools/test/quality/executable-quality.test.js:28,72` builds its transcript from
   the baseline value — update the fixture in the same change, and keep that test's own floor
   independent of the shipped one so it does not become self-confirming.

#### Scope
- Files: `design-prototype/tools/quality/executable-quality-baseline.json`,
  `design-prototype/tools/test/quality/executable-quality.test.js`

#### Definition of Done
- [ ] `minimum_tests` equals the count `npm run test` reports
- [ ] A scratch transcript one test below the new floor trips `TEST_COUNT_REGRESSION`
- [ ] `npm run test`, `npm run test:coverage`, lint, format green

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream D — Single-file configuration and text edits

Files owned: `pyproject.toml`, `.github/workflows/tests.yml`,
`tests/fixtures/skill-behaviour/context-budget.json`, `impl-verify/SKILL.md`.

### IMPL-11: Anchor the ruff exclusions to the repository root

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md#IV-05`
**Severity/Priority:** 💡 low
**Workstream:** D — Configuration
**Reasoning tier:** economy

#### Context
`pyproject.toml:28` reads `extend-exclude = ["docs", ".review-lineage-archive"]`. Unanchored, it
matches any directory named `docs` at any depth — measured: a Python fence under
`tests/fixtures/skill-behaviour/lifecycle-chain/docs/` is silently skipped. Zero effect today, but
wider than the immutable-artifact rationale that justified it.

#### What to do
1. Anchor both entries (`"/docs"`, `"/.review-lineage-archive"`).
2. Re-run the gate and confirm the discovery count is unchanged.

#### Scope
- Files: `pyproject.toml`

#### Definition of Done
- [ ] `ruff format --check .` still reports 90 files and passes
- [ ] A Python fence dropped into the fixture `docs/` tree is now **seen** by the gate (probe, then
      revert the probe)
- [ ] `ruff check`, `mypy` green

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-12: Exact-pin the Python dev tools

**Source:** `docs/audits/code-review-report-v10.md#CR-45`
**Severity/Priority:** 💡 low
**Workstream:** D — Configuration
**Reasoning tier:** economy

#### Context
`pyproject.toml:14-17` floats ruff, mypy and coverage in minor ranges with no lock, while the Node
side is exact-pinned. A patch release can change a lint or format result and redden CI with no
repository change — an asymmetry CR-15 explicitly deferred to this card.

#### What to do
1. Replace the three range specifiers with exact pins at the versions currently resolving.
2. Note in the same block that bumping is a deliberate one-line edit, matching the Node side.

#### Scope
- Files: `pyproject.toml`

#### Definition of Done
- [ ] All three dependencies use `==`
- [ ] The pinned versions are the ones measured on this tree — record `python3 -m ruff --version`,
      `mypy --version`, `coverage --version` in the impl report
- [ ] A clean `pip install -e ".[dev]"` followed by the full Python gate block is green

#### Edge cases
- If an exact pin fails to resolve on the CI Python (3.12), say so and stop rather than widening it
  back silently.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-13: One CI run per ref

**Source:** `docs/audits/code-review-report-v10.md#CR-31`
**Severity/Priority:** 💡 low
**Workstream:** D — Configuration
**Reasoning tier:** economy

#### Context
`tests.yml` triggers on `push:` (all branches) and `pull_request:`, so a PR branch runs both jobs
twice. The bigger everyday waste in this repository is different: a round pushes several commits in
a row and every superseded run keeps going.

#### What to do
1. Add a `concurrency` group keyed on the workflow and ref, with `cancel-in-progress: true`.
2. Leave the triggers alone unless the PR double-run also matters to the operator — say so in the
   impl report rather than deciding it here.

#### Scope
- Files: `.github/workflows/tests.yml`

#### Definition of Done
- [ ] The workflow parses as valid YAML and the `concurrency` block is keyed on
      `${{ github.workflow }}-${{ github.ref }}`
- [ ] No job, step, or permission is otherwise changed — diff is additive only

#### Dependencies
- Blocked by: none
- Blocks: IMPL-22 (same file, later round)

---

### IMPL-14: Close the context-budget figures finding

**Source:** `docs/audits/code-review-report-v10.md#CR-39`
**Severity/Priority:** 💡 low
**Workstream:** D — Configuration
**Reasoning tier:** economy

#### Context
Read this card's premise before doing anything: **most of CR-39 is already delivered.** IMPL-9 of
the previous round fixed the classifier and re-recorded all five families, and the verification
independently re-measured every one as exact. The review-family rationale now describes the
undercount as fixed rather than embedding it. What is left is one recorded decision and the
closure itself.

#### What to do
1. Re-measure all five families against the tree and confirm each `measured_max_bytes` still equals
   the live value. If this round's SKILL.md edits have moved any of them, do **not** re-record here
   — the single re-record belongs to the integration round, after every SKILL.md edit has landed
   (this is the procedure IMPL-9 established, and it is listed as an integration step below).
2. Settle the finding's second half in writing, in the fixture's `what_is_measured` field: the
   over-count direction (impl-guide counting `runtime-execution.md`'s provenance citation as a
   mandatory read) is deliberately **not** corrected, because narrowing the classifier trades a
   known over-count for a possible under-count, and an upper bound is the useful error direction
   for a budget.

#### Scope
- Files: `tests/fixtures/skill-behaviour/context-budget.json`

#### Definition of Done
- [ ] The measurement result is recorded in the impl report: per family, recorded vs. live
- [ ] `what_is_measured` names the over-count as a deliberate decision with its reason
- [ ] The behaviour suite is green

#### Dependencies
- Blocked by: none
- Blocks: nothing (the integration re-record is an orchestrator step, not a card)

---

### IMPL-15: Drop the duplicated trigger in impl-verify's description

**Source:** `docs/audits/operator-findings-20260803-1424.md#OP-02`
**Severity/Priority:** 💡 low
**Workstream:** D — Configuration
**Reasoning tier:** economy

#### Context
`impl-verify/SKILL.md:8-9` lists `"check implementation"` twice in the same sentence. Descriptions
are the routing corpus and count against the payload budget.

#### What to do
1. Delete the second occurrence. Change nothing else in the description.

#### Scope
- Files: `impl-verify/SKILL.md`

#### Definition of Done
- [ ] The trigger appears exactly once
- [ ] `tests/test_skill_behaviour.py` green, including the all-skills false-positive sweep
- [ ] `tools/skill_payload_budget.py` green

#### Dependencies
- Blocked by: none
- Blocks: IMPL-20 (re-tunes routing evidence against the descriptions this card changes)

---

## Workstream E — Downgrade licensing across guides

Files owned: `references/finding_guard.py`, `tests/test_finding_guard.py`.

### IMPL-16: Require exact refs when a report downgrades cards in more than one guide

**Source:** `docs/audits/code-review-report-v10.md#CR-32`
**Severity/Priority:** 💡 low
**Workstream:** E — Downgrade licensing
**Reasoning tier:** standard

#### Context
`_silent_downgrades` accepts a bare `IMPL-nn` as coverage for a downgraded card. Card IDs are only
unique within a guide, so one bare `IMPL-1` row licenses downgrades of `guideA#IMPL-1` **and**
`guideB#IMPL-1` in the same report. That is the same silent-licensing class the docstring already
reasons about ("accepting any finding row at all licensed a second, unnamed regression"), one
instance short.

#### What to do
1. When a report's downgraded cards span more than one guide, require an exact `path#IMPL-nn` ref
   for each; keep the bare-ID form working for the single-guide case, which is what committed
   reports use today.
2. Extend the docstring with the collision reasoning, in its existing style.
3. Derive the regression test from the invariant, not from today's corpus — a report downgrading
   one card in each of two guides with a single bare-ID row must fail; the same report with exact
   refs must pass; a single-guide report with a bare-ID row must stay green.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] The three scenarios above behave as stated, as scratch-repo fixtures
- [ ] `check --root . --base HEAD` on the live tree derives the same counts as before the change
- [ ] Reverting the change reddens only the new multi-guide test
- [ ] Full Python gates green

#### Edge cases
- `not checked` remains an abstention and must not be swept into the new rule.
- A report downgrading two cards **in the same guide** with one bare-ID row each keeps working.

#### Test scenarios
- **Unit:** the three fixtures above.
- **Integration:** live-corpus derivation identical before and after.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4 (same files, earlier round)
- Blocks: IMPL-27

---

## Workstream F — Python toolchain strictness

Files owned: `pyproject.toml`.

### IMPL-17: Claim the mypy strict ratchet

**Source:** `docs/audits/code-review-report-v10.md#CR-34`
**Severity/Priority:** 💡 low
**Workstream:** F — Toolchain
**Reasoning tier:** standard

#### Context
`python3 -m mypy --strict` passes clean on the current `files` list today — measured on this tree,
"Success: no issues found in 3 source files". The config does not set `strict = true`, so the
cleanliness is accidental and the next change can quietly lose it. `tests/` (~2,900 LOC) is
unchecked entirely.

#### What to do
1. Set `strict = true` under `[tool.mypy]` and confirm the gate still passes with no code change.
2. Measure what adding `tests` to `files` costs — run it, count the errors, and then decide: add it
   if the cost is small, or record the measured number and the decision not to. Do not add `tests`
   and then blanket-ignore the errors.

#### Scope
- Files: `pyproject.toml`

#### Definition of Done
- [ ] `strict = true` is set and `python3 -m mypy` passes with no source change
- [ ] The `tests/` measurement is recorded in the impl report with the resulting decision
- [ ] If `tests/` is added, `mypy` is green without per-file ignores; if not, the impl report says
      how many errors were measured

#### Edge cases
- `warn_unused_ignores` is already on; strict mode may make an existing ignore redundant — remove
  it rather than widening the config.

#### Dependencies
- Blocked by: IMPL-11, IMPL-12 (same file, earlier round)
- Blocks: nothing

---

## Workstream G — Permission allowlist hygiene

Files owned: `.claude/settings.json`, `CLAUDE.md` (Conventions section only — coordinate with the
orchestrator, which owns CLAUDE.md).

### IMPL-18: Prune the standing-approval list and write down the pruning rule

**Source:** `docs/audits/code-review-report-v10.md#CR-28`
**Severity/Priority:** 💡 low
**Workstream:** G — Permissions
**Reasoning tier:** standard

#### Context
Re-measured: the entry the finding named (`references/lineage-v4.py`) is **already gone** from
`.claude/settings.json`. What stands is the general shape of the problem. `Bash(git push*)`
pre-approves an action this repository's own operating rules say requires an explicit ask, and
`Bash(cp *)` is unbounded. Nothing here is an emergency; the point is that an allowlist grows by
accretion and nothing prunes it.

#### What to do
1. Remove `Bash(git push*)`. The justification is derivable rather than a preference: the standing
   instruction is that commits and pushes happen only when asked, so a blanket pre-approval
   contradicts a stated rule.
2. `Bash(cp *)` and `Bash(cd *)` are the operator's call, not the executor's. Do **not** change
   them; instead surface them in the impl report with what each currently permits, as a question
   for the operator.
3. Add one line to CLAUDE.md's Conventions: allowlist entries naming a specific file are pruned
   when that file retires, because the entry keeps granting execution to anything later planted at
   that path.

#### Scope
- Files: `.claude/settings.json`, `CLAUDE.md` (one Conventions line)

#### Definition of Done
- [ ] `Bash(git push*)` is gone; every other entry is byte-identical
- [ ] The file is valid JSON and the repository's own tooling still runs without new prompts for
      the commands the gate block uses
- [ ] The impl report lists `Bash(cp *)` and `Bash(cd *)` with the operator question, unmodified
- [ ] The Conventions line is added

#### Edge cases
- Do not "helpfully" tighten read-only entries; scope creep in a permissions file is exactly the
  failure mode this card is about.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream H — Nothing on disk escapes the coverage ratchet

Files owned: `design-prototype/tools/quality/check-node-coverage.js`,
`design-prototype/tools/quality/executable-quality-baseline.json`,
`design-prototype/tools/test/quality/*.js`.

### IMPL-19: Widen the executable inventory beyond `tools/`

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md#IV-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** H — Coverage inventory
**Reasoning tier:** standard

#### Context
IMPL-14 of the previous round made the inventory disk-derived, but rooted it at
`design-prototype/tools/`. A `.js` under `design-prototype/templates/` escapes it:
`proto-comments.js` happens to be floored because a test loads it, while `proto-tools.js` has no
floor and is invisible to the ratchet — the same "a file the ratchet cannot see" class the card set
out to close, one instance short.

#### What to do
1. Widen the inventory root to every repository `.js` under `design-prototype/`, keeping the single
   named `INVENTORY_EXCLUSIONS` list (`check-node-coverage.js:19-23`) as the only exclusion
   mechanism. The source finding prefers this over spot-flooring one file, because it restores
   "nothing on disk escapes the ratchet" as the invariant rather than patching an instance.
2. Floor `proto-tools.js` at its measured values, and any other file the widening surfaces.
3. If a widened root pulls in files that genuinely should not be floored, add them to the one named
   exclusion list with a reason — never a second list.

#### Scope
- Files: `design-prototype/tools/quality/check-node-coverage.js`,
  `design-prototype/tools/quality/executable-quality-baseline.json`,
  `design-prototype/tools/test/quality/executable-quality.test.js`

#### Definition of Done
- [ ] `npm run test:coverage` green with every `.js` under `design-prototype/` floored
- [ ] A scratch `.js` dropped into `design-prototype/templates/` fails with `INVENTORY_UNFLOORED`
- [ ] Removing any entry from `required_files` fails with the same code
- [ ] `proto-tools.js` appears in the coverage report with a floor
- [ ] CLAUDE.md's gotcha about the rule being rooted at `tools/` is updated to the new truth

#### Edge cases
- The disk walk must keep its symlink and `node_modules/` bounds — do not let the wider root
  reintroduce an unbounded traversal.
- `design-prototype/templates/` may hold browser-targeted files that no Node test can load; those
  are exactly the case for the named exclusion list with a written reason.

#### Test scenarios
- **Unit:** disk-sweep rule against a temp directory holding a `templates/`-shaped subtree.
- **Integration:** full `npm run test:coverage` on the real tree.

#### Dependencies
- Blocked by: IMPL-9, IMPL-10 (same files, earlier round)
- Blocks: nothing

---

## Workstream I — Routing evidence realism

Files owned: `tests/fixtures/skill-behaviour/routing-briefs.json`,
`tests/fixtures/skill-behaviour/families.json`, `tests/test_skill_behaviour.py`.

### IMPL-20: Paraphrase briefs and a written escalation trigger

**Source:** `docs/audits/code-review-report-v10.md#CR-38`
**Severity/Priority:** 💡 low
**Workstream:** I — Routing evidence
**Reasoning tier:** standard

#### Context
The routing briefs largely echo description vocabulary, so the suite proves description
separability rather than robustness to how a user actually writes. Note the scope reduction: the
strongest half of CR-38 is already closed — IMPL-13 replaced the curated forbidden lists with an
all-skills sweep with per-brief named allowances. What remains is the realism of the briefs
themselves and the missing decision record about when a model-in-the-loop golden set becomes
justified.

#### What to do
1. Add a bounded set of paraphrase briefs — one per family is enough — that avoid the target
   skill's own description tokens while still describing the same task.
2. Where a paraphrase legitimately fails to route, that is a finding about the description, not a
   reason to weaken the assertion. Record it and either fix the description or record the brief as
   a known limit with its measured score. Do not lower `claim_threshold`.
3. Write the escalation trigger into `families.json`: the concrete condition under which a
   deterministic token-overlap matcher stops being sufficient evidence and a model-in-the-loop
   golden set is justified.

#### Scope
- Files: `tests/fixtures/skill-behaviour/routing-briefs.json`,
  `tests/fixtures/skill-behaviour/families.json`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] At least one paraphrase brief per family, each documented as a paraphrase
- [ ] The all-skills false-positive sweep stays green with no new global tolerance and no lowered
      threshold; any new allowance carries a non-empty reason as the existing rule requires
- [ ] The escalation trigger is a written condition in `families.json`, not an intention
- [ ] Full Python gates green

#### Edge cases
- A paraphrase that scores below threshold for its own expected skill is a real result — report it
  rather than rewording the brief until it passes, which would just re-create the self-confirming
  suite in a new costume.

#### Dependencies
- Blocked by: IMPL-14, IMPL-15 (fixture and description ownership, earlier round)
- Blocks: IMPL-24 (same test module, later round)

---

## Workstream J — Install and uninstall recover the same failure

Files owned: `uninstall.sh`, `tests/test_install_contract.py`.

### IMPL-21: Make uninstall able to clean a moved repository

**Source:** `docs/audits/operator-findings-20260803-1424.md#OP-01`
**Severity/Priority:** 💡 low
**Workstream:** J — Install/uninstall
**Reasoning tier:** standard

#### Context
`uninstall.sh:26-31` removes a link only when `readlink` still starts with the current `$REPO_DIR`.
After a repository move every link points at the old path, so uninstall reports `0 skill(s)
unlinked` while 18 dangling links remain. IMPL-18 of the previous round gave `install.sh:67-75`
exactly the missing branch, so the two halves of one documented remedy now disagree.

#### What to do
1. Mirror the install-side reasoning: a link at a managed skill name that no longer resolves is
   removable by this script.
2. Decide the one judgment install never had to make — a dangling link whose dead target never
   pointed into this repository. The conservative answer is to name it and leave it, which is still
   far better than today's silent `0`. Whichever you choose, write the reason in the code comment,
   as `install.sh` does.

Follow the pattern in: `install.sh:67-75` (dangling-first, ownership-second ordering).

#### Scope
- Files: `uninstall.sh`, `tests/test_install_contract.py`

#### Definition of Done
- [ ] A moved-repository fixture: install from path A, physically rename to path B, run
      `uninstall.sh` from B → the stale links are removed (or named, per the decision) and the
      count reported is not zero
- [ ] A foreign **resolving** link is still never touched — this must stay green under the revert
      check, the way `test_foreign_valid_symlink_stays_untouched` does for install
- [ ] Reverting the new branch reddens only the new moved-repo uninstall test
- [ ] ShellCheck at `--severity=error` green

#### Edge cases
- Run the symlink-contract assertions in the main tree, never a worktree — `core.symlinks=false`
  materializes the `{skill}/references` links as text files and fakes 18 failures.

#### Test scenarios
- **Contract:** the moved-repo uninstall fixture beside the existing moved-repo install fixture.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream K — Branch coverage for the integrity gate

Files owned: `.github/workflows/tests.yml`, `CLAUDE.md` (Quality-gates block only), `AGENTS.md`,
`README.md`.

### IMPL-22: Measure Python coverage by branch, not by line

**Source:** `docs/audits/operator-findings-20260803-1424.md#OP-04`
**Severity/Priority:** 💡 low
**Workstream:** K — Coverage measurement
**Reasoning tier:** standard

#### Context
IMPL-15 shipped two line-based coverage floors. `references/finding_guard.py` is almost entirely
conditional logic, which is exactly where line coverage flatters. The branch figures are already
measured — 83% for the guard and 47% for `tools/`, against line floors of 85% and 54% — so only the
flag and the two numbers are missing.

#### What to do
1. Add `--branch` to the `coverage run` invocation and re-floor both reports at the measured branch
   values, as a true ratchet with no slack.
2. The command block appears in four places kept byte-identical by
   `tests/test_version_consistency.py` — the workflow plus the CLAUDE.md, AGENTS.md and README.md
   gate lists. Move all four together.
3. Put the flag on the command line, not in a `[tool.coverage]` section: `pyproject.toml` belongs
   to another workstream this round and must not be co-owned.

#### Scope
- Files: `.github/workflows/tests.yml`, `CLAUDE.md` (gate block), `AGENTS.md`, `README.md`

#### Definition of Done
- [ ] Both floors are branch-based and equal the freshly measured values — re-measure rather than
      trusting the recorded 83/47
- [ ] `tests/test_version_consistency.py` passes, proving the four copies agree
- [ ] A scratch discovery that drops the guard's own tests still fails the floor loudly
- [ ] The workflow parses as valid YAML; CI runtime is not doubled (one wrapped run, as before)

#### Edge cases
- Branch coverage can *rise* on some files; floor at what is measured, never above it.

#### Dependencies
- Blocked by: IMPL-13 (same workflow file, earlier round)
- Blocks: nothing

---

## Workstream L — Severity vocabulary across review families

Files owned: `references/review-lifecycle.md` (or a new small reference), `impl-guide/SKILL.md`.

### IMPL-23: Define what a severity filter means for every source vocabulary

**Source:** `docs/audits/code-review-report-v10.md#CR-36`
**Severity/Priority:** 💡 low
**Workstream:** L — Severity vocabulary
**Reasoning tier:** standard

#### Context
`impl-guide`'s severity filter is defined in ❌/⚠️/💡 terms, but `conversion-review` findings carry
expected-value fields and `legal-review` uses exposure labels. `/impl-guide <conversion report>
critical` therefore has no defined meaning today — for two shipped skills whose reports are meant
to feed this one.

#### What to do
1. Read how `conversion-review`, `legal-review`, `ux-review`, `product-review` and `vault-review`
   actually label severity in their emitted reports. Do not invent vocabularies; take what the
   skills emit.
2. Write one mapping table — each source vocabulary's labels onto `critical` / `medium` / `low`.
3. Put it in one home and cite it from `impl-guide/SKILL.md`'s INPUT section rather than restating
   it there. Follow the pattern `references/version-display.md` and `references/review-areas.md`
   established: one authority, cited.

#### Scope
- Files: `references/review-lifecycle.md` or a new `references/severity-mapping.md`,
  `impl-guide/SKILL.md`
- New files: at most one

#### Definition of Done
- [ ] Every severity vocabulary a shipped review skill emits appears in the table with an
      unambiguous mapping
- [ ] `impl-guide/SKILL.md` cites the table once and restates none of it
- [ ] `tools/skill_payload_budget.py` and the behaviour suite green; the delivery family stays
      under its context ceiling

#### Edge cases
- A vocabulary with no clean three-way mapping (a continuous expected-value field) needs a stated
  rule, e.g. a threshold — say what it is rather than leaving the reader to guess.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-25 (same file, later round)

---

## Workstream M — Version display targets

Files owned: `conversion-review/SKILL.md`, `legal-review/SKILL.md`, `merge-reviews/SKILL.md`,
`ux-review/SKILL.md`, `tests/test_skill_behaviour.py`.

### IMPL-24: Every skill citing the version-display rule names its own target

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md#IV-01`
**Source:** `docs/audits/code-review-report-v10.md#CR-06`
**Severity/Priority:** ⚠️ medium
**Workstream:** M — Version display
**Reasoning tier:** high

#### Context
Two still-open refs, one gap. `references/version-display.md:14-15` requires each citing skill to
name its display target; `conversion-review/SKILL.md:13`, `legal-review/SKILL.md:12`,
`merge-reviews/SKILL.md:11` and `ux-review/SKILL.md:12` cite it without one. The previous round's
`IMPL-3` met 14 of 18 and was marked `partial`, which reopened `CR-06` — whose own recommendation
was "cite it everywhere with a per-skill display target (the ux-review pattern)". Both refs must be
cited by this card or one of them stays open forever.

#### What to do
1. Add the display target to each of the four citing lines, naming that skill's real target — the
   `**Toolkit version:**` line in report metadata for the three review skills, and the consolidated
   report metadata for `merge-reviews`. Verify each against what the skill actually emits; do not
   copy a target from a sibling.
2. Add a behaviour-suite guard. **Derive it from the citation, not from a file list**: for every
   `SKILL.md` that cites `references/version-display.md`, assert the citing line also names a
   target. A guard that enumerates today's 18 skills is the narrow-guard failure this repository
   has already recorded twice — a new skill added tomorrow must be covered automatically.
3. The failure message must name the skill and the citing line.

#### Scope
- Files: `conversion-review/SKILL.md`, `legal-review/SKILL.md`, `merge-reviews/SKILL.md`,
  `ux-review/SKILL.md`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] All 18 skills cite the reference exactly once **and** name a display target
- [ ] The new guard is red when any one citing line loses its target — probe all four, not one
- [ ] The guard is derived from the citation: adding a scratch nineteenth skill that cites the
      reference without a target reddens it
- [ ] Payload budget and full behaviour suite green
- [ ] CLAUDE.md's Conventions note that four skills still cite it target-less is removed, since it
      stops being true

#### Edge cases
- Per-artifact targets legitimately differ (guide metadata header, report metadata, snapshot
  header, start of output). The guard checks that a target is named, never which one.

#### Test scenarios
- **Unit:** citation-derived sweep over every `SKILL.md`; scratch-skill non-vacuity case.

#### Dependencies
- Blocked by: IMPL-20 (same test module, earlier round)
- Blocks: nothing

---

## Workstream N — Tier is a round-assignment key

Files owned: `impl-guide/SKILL.md`, `references/runtime-execution.md`,
`tests/test_lightweight_contract.py`.

### IMPL-25: Compose rounds by tier first, then split by file ownership

**Source:** `docs/audits/operator-findings-20260803-1413.md#OP-01`
**Source:** `docs/audits/operator-findings-20260803-1410.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** N — Execution-plan composition
**Reasoning tier:** high

#### Context
Two open refs, one rule. The 1410 finding said a mixed-tier bundle should state its resolved tier
"when a mixed bundle is unavoidable"; the 1413 finding removed that escape clause after the
operator's challenge — a mixed bundle is never *forced by files*, because a card can always move to
another round. A card planned from the 1410 wording would build the weaker rule, so both refs stay
open until one card closes them together.

Measured cost of the current behaviour: of four `economy` cards in the v10 medium round, only the
one that happened to sit alone in its workstream actually ran at `economy`; two ran on a 10×-rate
model and one on a 3×-rate model, purely through bundling, and all four verified clean.

#### What to do
1. In `impl-guide/SKILL.md`'s Step 4 and the Execution-plan template: rounds are composed **by tier
   first** (`economy`, then `standard`, then `high`), and file ownership splits *within* a round.
2. State that a bare tier range in an agent line (`reasoning: economy → high`) is a plan defect, not
   a notation — the adapter maps one tier to one setting and silently takes `max()` otherwise.
3. State the cost accounting: what argues against a tier split is the **extra round boundary** — one
   more serialization point and one more orchestrator gate pass — never "the files forbid it". A
   plan that knowingly keeps a mixed bundle states that boundary cost and names the cards paying the
   uplift. It may not cite file ownership as the reason.
4. In `references/runtime-execution.md` Step 2: add the missing resolution rule for a knowingly-kept
   mixed bundle — it runs at the strongest tier among its cards, and the implementation report
   records which cards were uplifted and what round boundary the split would have cost.
5. Add a contract test asserting no agent line in a guide's execution plan carries a bare tier
   range. Derive the check from the notation (an agent line naming two tier words), not from a list
   of known guides.

**This guide's own Execution plan is the worked example** — it is composed tier-first, carries no
mixed bundle, and states the boundary cost it pays. Use it as the fixture shape, and check the rule
you write against it.

#### Scope
- Files: `impl-guide/SKILL.md`, `references/runtime-execution.md`,
  `tests/test_lightweight_contract.py`

#### Definition of Done
- [ ] `impl-guide/SKILL.md` states the tier-first composition rule, the range prohibition, and the
      round-boundary cost accounting
- [ ] `references/runtime-execution.md` Step 2 resolves a knowingly-kept mixed bundle explicitly
- [ ] The contract test reddens on a fixture agent line carrying `economy → high` and stays green
      on this guide's own plan
- [ ] The three previous v10 guides remain readable — the test must not retroactively fail
      committed artifacts, which are immutable and cannot be fixed
- [ ] Payload budget green; the delivery family stays under its context ceiling

#### Edge cases
- A single-card agent has one tier by construction; the rule must not produce noise there.
- An agent line legitimately naming a tier inside prose (a rationale sentence) is not an agent-line
  tier range — anchor the check to the agent-line notation.
- The immutability guard means the test can only apply to newly written guides; scope it to the
  file under test or to a fixture, never to a sweep over `docs/impl-guides/`.

#### Test scenarios
- **Unit:** fixture execution plans, one with a range and one tier-first, in
  `tests/test_lightweight_contract.py`.

#### Dependencies
- Blocked by: IMPL-23 (same `impl-guide/SKILL.md`, earlier round — preserve its citation)
- Blocks: nothing

---

## Workstream O — The largest skill payload

Files owned: `design-prototype/SKILL.md`, `references/design-prototype-*.md` (new),
`tools/skill_payload_budget.py`, `CLAUDE.md` (Quality-gates target wording only).

### IMPL-26: Decide the design-prototype payload, in one direction or the other

**Source:** `docs/audits/operator-findings-20260803-1424.md#OP-03`
**Severity/Priority:** 💡 low
**Workstream:** O — Skill payload
**Reasoning tier:** high

#### Context
`design-prototype/SKILL.md` is 39,579 B against a 30,000 B target, and has been over it across
several rounds — each of which measured it and moved on. CLAUDE.md simultaneously calls the skill
"intentionally richer" and states a 30 KB target with no waiver mechanism. The result is a
permanently ambiguous gate: `skill_payload_budget.py` prints `over-target` and passes.

#### What to do
Pick one and finish it.

**Either** move the on-demand-only material off the mandatory path into
`references/design-prototype-*.md` files the skill loads when it needs them — the mechanism the
review skills already use for area checklists. Preserve every documented flow: the tools, templates,
stakeholder-comment loop, HTML ↔ `.fig` pipeline, and the manual Figma-import acceptance step.

**Or** record an explicit, measured exemption for this one skill — in `skill_payload_budget.py` as
a named entry with a reason, and in CLAUDE.md's Quality-gates section — stating why its mandatory
path is genuinely 40 kB.

What is not acceptable is a third round that measures it and leaves it undecided.

#### Scope
- Files: `design-prototype/SKILL.md`, new `references/design-prototype-*.md` files (extraction
  route), `tools/skill_payload_budget.py` and `CLAUDE.md` Quality-gates wording (exemption route)

#### Definition of Done
- [ ] Either `design-prototype` is under 30,000 B, or the budget tool carries a named exemption with
      a written reason and CLAUDE.md says the same thing
- [ ] `tools/skill_payload_budget.py` reports no unexplained `over-target` entry
- [ ] The design family's `measured_max_bytes` in `context-budget.json` is left for the integration
      re-record — do not edit that fixture from this workstream
- [ ] Every design-prototype Node test, the coverage ratchet, lint and format stay green
- [ ] The skill's documented triggers and flows are unchanged in behaviour — a reader following
      SKILL.md reaches the same procedures

#### Edge cases
- Extraction must not put a mandatory read behind a conditional phrasing just to lower the measured
  number; the classifier counts unconditional mentions and gaming it would be a worse defect than
  the size.
- If extraction turns out to cost more than it saves, that is a legitimate finding — take the
  exemption route and record the measurement that decided it.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream P — Shared test scaffolding

Files owned: `tests/support.py` (new), `tests/test_finding_guard.py`,
`tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py`.

### IMPL-27: One home for the repeated test helpers

**Source:** `docs/audits/code-review-report-v10.md#CR-42`
**Severity/Priority:** 💡 low
**Workstream:** P — Test scaffolding
**Reasoning tier:** high

#### Context
`load_guard()` is copy-pasted verbatim in three test modules, and section-extraction and git-init
helpers repeat across test files. The Rule of Three is explicitly met — which is the repository's
own criterion, the same one that justified leaving two-occurrence duplication alone in IMPL-21.

This card runs **last** on purpose: five earlier cards edit these same three modules, and
consolidating scaffolding before they land would mean doing it twice.

#### What to do
1. Add `tests/support.py` holding the loader and the genuinely repeated helpers.
2. Move only helpers at three or more occurrences. Two-occurrence helpers stay where they are, by
   the same rule that keeps them.
3. Be careful with git-init and scratch-repo helpers: they carry test isolation. A consolidated
   version that changes fixture lifetime or working directory can make tests pass for the wrong
   reason.

#### Scope
- Files: `tests/support.py` (new), `tests/test_finding_guard.py`,
  `tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py`
- New files: `tests/support.py`

#### Definition of Done
- [ ] Each moved helper is defined exactly once across `tests/`
- [ ] `python3 -m unittest discover -s tests -t .` collects the **same test count** as before the
      change — a helper move that silently drops a test is the failure mode here
- [ ] Both Python coverage floors still pass at their post-IMPL-22 branch values
- [ ] `tests/support.py` is not itself collected as a test module by discovery
- [ ] `ruff format --check`, `ruff check`, `mypy` (strict, post-IMPL-17) clean

#### Edge cases
- Scratch-repo helpers must keep creating a fresh temp repository per test; if consolidation would
  share one across tests, do not consolidate that helper.
- If `mypy` now covers `tests/` (IMPL-17's decision), `support.py` must be typed to the same
  standard.

#### Test scenarios
- **Integration:** full suite, test count compared before and after.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-16, IMPL-17, IMPL-20, IMPL-22, IMPL-24
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Tier-first round composition; bare tier ranges are plan defects | IMPL-25 | `impl-guide/SKILL.md`, `references/runtime-execution.md` | every future guide |
| Severity-mapping table for non-code review vocabularies | IMPL-23 | `references/severity-mapping.md` or `review-lifecycle.md` | `impl-guide` |
| Citation-derived display-target guard | IMPL-24 | `tests/test_skill_behaviour.py` | every future skill |
| Shared test-support module | IMPL-27 | `tests/support.py` | every future test module |
| Inventory root spanning all of `design-prototype/` | IMPL-19 | `quality/check-node-coverage.js` | the coverage ratchet |

Pattern-creating cards run before or after their users as the rounds require: IMPL-23 (Round 2)
before IMPL-25 (Round 3) in the shared `impl-guide/SKILL.md`; IMPL-27 (Round 4) last, after every
card that edits the three test modules it consolidates.

---

## Execution plan

Runtime and workspace mode resolve at execution time per `references/runtime-execution.md`.
**Expect shared working directory**: `core.symlinks=false` makes worktrees unfaithful for this
repository (every `{skill}/references` symlink materializes as a 13-byte text file), so isolation
would be faked, not provided. No card declares `Requires:`; each agent owns exactly the files listed
for it and no path is owned by two agents in the same round. `CHANGELOG.md`, `version.txt` and
CLAUDE.md's Current-state section stay with the orchestrator.

### Composition rule applied here

Rounds are composed **by reasoning tier first**, and file ownership splits within a round. This is
`docs/audits/operator-findings-20260803-1413.md#OP-01` applied to this guide rather than only
planned in it. Consequences, stated rather than implied:

- **No agent line carries a tier range.** Every agent below has exactly one tier, so nothing
  silently resolves to `max()`.
- **No mixed bundle is kept.** There is therefore no uplift to declare and no card paying one.
- **The cost I pay for that is two extra round boundaries.** A file-ownership-only plan would fit
  this work into two work rounds plus integration; tier-first ordering makes it four plus
  integration — two more serialization points and two more orchestrator gate passes.
- **What the two boundaries buy, counted:** under file-ownership-only grouping, 11 of the 15
  `economy` cards would share an agent with a more expensive card and inherit its tier —
  IMPL-1/2/3/4 with IMPL-16 and IMPL-27 on the guard modules (uplifted to `high`), IMPL-11/12 with
  IMPL-17 on `pyproject.toml`, IMPL-13 with IMPL-22 on the workflow, IMPL-14 with IMPL-20 on the
  behaviour fixtures, IMPL-9/10 with IMPL-19 on the Node quality tree, IMPL-15 with IMPL-24 on the
  SKILL.md set (uplifted to `high`). Five of those eleven would run at `high`. Only Workstream B's
  four shell cards would have escaped, because nothing else in the batch touches those files.

Ordering within the tier sequence is also what the dependency graph wants: every card that
consolidates or tightens a shared surface (IMPL-16, IMPL-19, IMPL-22, IMPL-24, IMPL-27) runs after
the cheap mechanical edits to the same files, not before.

### Round 1 — `economy` (4 agents, parallel)

- **Agent 1 — Workstream A: Integrity guard** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 (IMPL-1 before
  IMPL-2) — files: `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: S —
  reasoning: economy
- **Agent 2 — Workstream B: Shell setup and language** — IMPL-5, IMPL-6, IMPL-7, IMPL-8 — files:
  `brain-memory/setup/{doctor,setup,lib}.sh`, `references/review-areas.md`,
  `tests/test_brain_memory_contract.py` — complexity: M — reasoning: economy
- **Agent 3 — Workstream C: Node quality gates** — IMPL-9, IMPL-10 — files:
  `design-prototype/tools/package.json`, `design-prototype/tools/quality/executable-quality-baseline.json`,
  `design-prototype/tools/test/quality/executable-quality.test.js` — complexity: S — reasoning: economy
- **Agent 4 — Workstream D: Configuration and text** — IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15
  — files: `pyproject.toml`, `.github/workflows/tests.yml`,
  `tests/fixtures/skill-behaviour/context-budget.json`, `impl-verify/SKILL.md` — complexity: S —
  reasoning: economy

### Round 2 — `standard` (7 agents, parallel; after Round 1)

- **Agent 5 — Workstream E: Downgrade licensing** — IMPL-16 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: Toolchain strictness** — IMPL-17 — files: `pyproject.toml` —
  complexity: S — reasoning: standard
- **Agent 7 — Workstream G: Permission allowlist** — IMPL-18 — files: `.claude/settings.json`,
  `CLAUDE.md` (one Conventions line, coordinated with the orchestrator) — complexity: S —
  reasoning: standard
- **Agent 8 — Workstream H: Coverage inventory** — IMPL-19 — files:
  `design-prototype/tools/quality/check-node-coverage.js`, the baseline JSON, its quality test —
  complexity: M — reasoning: standard
- **Agent 9 — Workstream I: Routing evidence** — IMPL-20 — files:
  `tests/fixtures/skill-behaviour/{routing-briefs,families}.json`, `tests/test_skill_behaviour.py`
  — complexity: M — reasoning: standard
- **Agent 10 — Workstream J: Install/uninstall symmetry** — IMPL-21 — files: `uninstall.sh`,
  `tests/test_install_contract.py` — complexity: S — reasoning: standard
- **Agent 11 — Workstream K: Branch coverage** — IMPL-22 — files: `.github/workflows/tests.yml`,
  `CLAUDE.md` (gate block), `AGENTS.md`, `README.md` — complexity: S — reasoning: standard
- **Agent 12 — Workstream L: Severity vocabulary** — IMPL-23 — files:
  `references/severity-mapping.md` (or `review-lifecycle.md`), `impl-guide/SKILL.md` — complexity:
  M — reasoning: standard

Agent 11 touches four files for a one-flag, two-number change: three of them are a gate block a
shipped test asserts byte-identical, so the file count is propagation rather than cross-module
reasoning. That is the named reason it is `standard` and not `high` under the file-count rule.

### Round 3 — `high` (3 agents, parallel; after Round 2)

- **Agent 13 — Workstream M: Version display targets** — IMPL-24 — requires: Round 2's
  `tests/test_skill_behaviour.py` edits final — files: `conversion-review/SKILL.md`,
  `legal-review/SKILL.md`, `merge-reviews/SKILL.md`, `ux-review/SKILL.md`,
  `tests/test_skill_behaviour.py` — complexity: M — reasoning: high
- **Agent 14 — Workstream N: Tier-ordered rounds** — IMPL-25 — requires: Workstream L — files:
  `impl-guide/SKILL.md`, `references/runtime-execution.md`, `tests/test_lightweight_contract.py` —
  complexity: M — reasoning: high
- **Agent 15 — Workstream O: Skill payload decision** — IMPL-26 — files:
  `design-prototype/SKILL.md`, new `references/design-prototype-*.md`,
  `tools/skill_payload_budget.py`, `CLAUDE.md` (target wording) — complexity: L — reasoning: high

### Round 4 — `high` (1 agent; after Round 3)

- **Agent 16 — Workstream P: Test scaffolding** — IMPL-27 — requires: every card touching the three
  test modules — files: `tests/support.py` (new), `tests/test_finding_guard.py`,
  `tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py` — complexity: M —
  reasoning: high

Round 4 exists because of a real dependency, not a tier boundary: IMPL-27 consolidates scaffolding
that five cards across Rounds 1–3 edit. Splitting it out of Round 3 costs one more boundary and
avoids consolidating the same helpers twice.

### Round 5 — Integration (sequential, orchestrator)

- Full gate block from CLAUDE.md, including the new branch-coverage floors and
  `finding_guard.py check --root . --base <round base>` over the whole round.
- **Single context-budget re-record.** Every family figure is re-measured once, here, after all
  SKILL.md edits have landed (IMPL-15 in Round 1, IMPL-24 and IMPL-26 in Round 3). This is the
  procedure IMPL-9 of the previous round established, and IMPL-14's DoD depends on it.
- Cross-workstream consistency: the four gate-list copies agree; no helper is defined twice; the
  CLAUDE.md gotchas retired by IMPL-9, IMPL-19 and IMPL-24 are actually removed.
- CHANGELOG entry and the version bump per the `start-impl` procedure (the operator approves the
  level), then the round commit.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 4 parallel | 15 | S–M | economy | none |
| 2 | 8 parallel | 8 | S–M | standard | Round 1 |
| 3 | 3 parallel | 3 | M–L | high | Round 2 |
| 4 | 1 | 1 | M | high | Round 3 |
| 5 | 1 sequential | integration | M | high | Round 4 |

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md`, `docs/audits/code-review-report-v10.md`, `docs/audits/operator-findings-20260803-1413.md`, `docs/audits/operator-findings-20260803-1410.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md`, `docs/audits/operator-findings-20260803-1424.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md#{IV-01,IV-02,IV-03,IV-04,IV-05}`, `docs/audits/code-review-report-v10.md#{CR-06,CR-25,CR-26,CR-28,CR-29,CR-31,CR-32,CR-33,CR-34,CR-36,CR-37,CR-38,CR-39,CR-40,CR-42,CR-44,CR-45}`, `docs/audits/operator-findings-20260803-1413.md#OP-01`, `docs/audits/operator-findings-20260803-1410.md#OP-01`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md#IV-01`, `docs/audits/operator-findings-20260803-1424.md#{OP-01,OP-02,OP-03,OP-04}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`
