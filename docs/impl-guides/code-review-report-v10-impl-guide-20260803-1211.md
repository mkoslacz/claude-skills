# Implementation Guide — v10 medium closure

**Source report:** `docs/audits/code-review-report-v10.md`
**Generated:** 2026-08-03 12:11
**Severity filter:** medium — ❌ critical findings CR-01..CR-03 are already closed by
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md`;
this guide plans the 21 ⚠️ medium findings CR-04..CR-24. The 21 💡 low findings CR-25..CR-45 and
the verify report's `IV-01` remain open in their source artifacts by explicit operator decision
("mediums first; lows stay open for a later batch") and are deliberately not planned here. IV-01
is a natural rider for the next low batch — its ready-made fixture template (F6) is documented in
the verify report.
**Predecessor (different scope, not a re-plan):**
`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000.md` (critical filter, closed).
**Toolkit version:** 5.5.1

## Operator triage (trzeba / warto / masturbacja)

Every medium passed the cost/benefit filter; none was rejected outright. Four deliberate scope
decisions are embedded in cards and flagged for operator review:

| Finding | Verdict | One-line rationale |
|---|---|---|
| CR-14 | trzeba | Latent gate deadlock: the first report quoting unformatted Python blocks committing future reports — the toolkit's primary output. |
| CR-15 | warto | A committed config claims a protection that no longer runs; deletion is free and Git-recoverable. |
| CR-06 | trzeba | One runtime rule in three measurably diverged forms — the audit's most repeated failure class. |
| CR-07 | trzeba | The Codex entry point states 5.3.0 while version.txt is 5.5.1 (drift grew since the audit); no test derives the invariant. |
| CR-09 | trzeba | Area 24 is silently dropped from two review flows — real coverage loss. |
| CR-04 | trzeba | Probe-verified immutability bypass; same invariant class as critical CR-01. |
| CR-20 | trzeba | A typo'd CI `--root` silently disables the entire gate (fail-open). |
| CR-13 | warto | HAND-nn's declared carry-forward contradicts the no-loss guarantee. **Scope decision:** resolved as an explicit documented boundary, not guard machinery — the repo's own rule ("no machinery without a measured failure") decides it; zero committed reports carry HAND rows today. |
| CR-05 | warto | The context-budget instrument undercounts by 36% and falsifies its own "upper bound" claim. |
| CR-08 | warto | Wrap-up's version assessment is wrong by five releases; 59 stale `impl-save/*` tags contradict the documented mandate. **Scope decision:** no retroactive backfill of the seven historical `v*` tags — no consumer needs them, CHANGELOG covers history; that half would be masturbacja. |
| CR-10 | warto | The two highest-exposure untrusted readers are the two unwired ones. |
| CR-11 | warto | The Polish profile governs two surfaces that never load it, and its own template violates it. |
| CR-12 | warto | Polish briefs measurably misroute — the operator works in Polish daily. |
| CR-16 | warto | A 366-LOC orchestrator sits at 0% coverage invisible to the ratchet; 7 of ~13 files floored. **Scope decision:** the comments.js split stays deferred tech debt ("when next touched", per the report's own Technical Debt section) — not part of this card. |
| CR-17 | warto | The repo's own Tier-2 doctrine demands measuring finding_guard; asymmetric with Node. **Scope decision:** mutation testing excluded — the report itself calls it optional. |
| CR-19 | trzeba | A fully successful apply exits 1 — any `$?`-checking caller sees a false failure. |
| CR-18 | warto | The riskiest shipped code (rewrites the user's CLAUDE.md/settings.json) has zero tests while every needed seam exists. |
| CR-21 | warto | The documented moved-repo remedy measurably does not recover. |
| CR-22 | trzeba | The documented invocation silently breaks every raster image; probe-verified one-line fix. |
| CR-23 | warto | The flagship `.fig` export has no executable verification path. **Scope decision:** donor-fixture route chosen (base64 text fixture, preserving the zero-binary tree) with the manual-Figma-import hop documented as an explicit acceptance step; fallback inside the card if a clean synthetic donor proves non-reproducible. |
| CR-24 | warto | Doctor validates exactly what setup writes from a second copy of the constants — divergence mis-reports silently. |

---

## Cards

### IMPL-1: Exclude immutable document trees from the ruff format gate

**Source:** `docs/audits/code-review-report-v10.md#CR-14`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — Python gates
**Reasoning tier:** standard

#### Context
`ruff format --check .` covers ~362 tracked `.md` files including 281 immutable ones under
`docs/`, and ruff 0.16 reformats Python fences inside Markdown (audit-verified). The first report
quoting real non-ruff-formatted Python fails the gate, and the only ruff-offered fix is rewriting
an immutable committed artifact — which `finding_guard` then rejects. The gate set is latently
self-contradictory.

#### What to do
1. In `pyproject.toml` under `[tool.ruff]`, add `extend-exclude = ["docs", ".review-lineage-archive"]`.
   Keep `references/*.md` in scope — those are actively maintained procedure files.
2. During implementation, probe once: a scratch `docs/` file with a deliberately non-ruff-formatted
   Python fence must pass `ruff format --check .`. No permanent test — a future removal of the
   exclude fails loudly (ruff errors on existing docs/), not silently, so a pin would guard nothing.
   Record the probe in the impl report.

#### Scope
- Files: `pyproject.toml`

#### Definition of Done
- [ ] `ruff format --check .` and `ruff check .` pass on the current tree
- [ ] The scratch-fence probe passes and is recorded in the impl report
- [ ] All other Python gates stay green

#### Edge cases
- `.review-lineage-archive/` is inert historical evidence — excluded, never reformatted.

#### Test scenarios
- **Integration:** full gate list from CLAUDE.md runs green.

#### Dependencies
- Blocked by: none. Blocks: nothing (IMPL-4 lists gates but the command text is unchanged).

---

### IMPL-2: Delete the dead Python-coverage checker cluster

**Source:** `docs/audits/code-review-report-v10.md#CR-15`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Node quality inventory
**Reasoning tier:** economy

#### Context
The f1f4cad reset left dead quality infrastructure: a 146-line
`design-prototype/tools/quality/check-python-coverage.py` nothing invokes (only self-reference in
the tree), a `terminal_python` section in `executable-quality-baseline.json` ratcheting a file that
commit deleted (`brain-memory/tools/terminal_continuation.py`), and orphaned
`tests/fixtures/review-findings/` fixtures (zero inbound references). A committed config claims a
protection that no longer runs.

#### What to do
1. Re-verify with greps that nothing references the three targets (script name, `terminal_python`,
   `review-findings`) outside themselves, then delete: the script, the `terminal_python` section of
   the baseline JSON, and the `tests/fixtures/review-findings/` directory — one commit, recoverable
   from Git.
2. If `check-node-coverage.js` or its tests read the `terminal_python` key, adjust them to the
   node-only schema in the same commit.

#### Scope
- Files: `design-prototype/tools/quality/check-python-coverage.py` (delete),
  `design-prototype/tools/quality/executable-quality-baseline.json`,
  `tests/fixtures/review-findings/` (delete)

#### Definition of Done
- [ ] Greps for all three names return only historical `docs/` artifacts
- [ ] `npm run test` and `npm run test:coverage` green; full Python suite green
- [ ] One commit contains the whole deletion

#### Edge cases
- Baseline `schema` field: keep the existing schema id unless the checker validates section
  presence — then follow what the checker's schema handling requires.

#### Test scenarios
- **Integration:** `npm run test:coverage` still enforces the node section after the deletion.

#### Dependencies
- Blocked by: none. Blocks: IMPL-14 edits the same baseline file — same workstream, run IMPL-2 first.

---

### IMPL-3: One home for the version-display rule

**Source:** `docs/audits/code-review-report-v10.md#CR-06`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Skill-doc single authority
**Reasoning tier:** high

#### Context
One runtime rule exists in three diverging forms: `references/version-display.md` (correct
two-hops-up path, "say so once and continue"), 12 SKILL.md inline paraphrases with an off-by-one
path ("real path → parent dir → `version.txt`" — the skill directory holds no version.txt) and
"skip silently", and open-threads which displays no version at all although the reference declares
itself "shared procedure for every skill". The 12 carriers: vault-review, start-impl,
product-review, brain-memory, extended-code-review, impl-guide, learn-project, kickstart,
impl-verify, redo-code-review, latest-changes-review, session-wrap-up. The wired-correctly five
(ux-review, design-prototype, legal-review, conversion-review, merge-reviews) cite the reference
in their preamble.

#### What to do
1. Delete all 12 inline paraphrase blocks. Replace each with a citation of
   `references/version-display.md` following the wired-five pattern, and name each skill's display
   target on the citing line (the reference requires that): guides → guide metadata header,
   reports → report metadata, wrap-up → its summary, etc. Keep each skill's existing target where
   one was already named by the paraphrase.
2. **Decision (record in impl report): open-threads is wired too** — the reference is declared
   shared for every skill; its display target is the snapshot metadata header. Consistency beats
   the one-skill exemption.
3. Verify `references/version-display.md` itself needs no change (its two-hops-up wording is
   correct); fix it only if a paraphrase-era error is found inside it.

#### Scope
- Files: the 12 SKILL.md files above + `open-threads/SKILL.md` (13 total)

#### Definition of Done
- [ ] Grep for "parent dir" / "skip silently" version wording finds nothing outside
      `references/version-display.md` and historical `docs/`
- [ ] All 18 skills cite `references/version-display.md` exactly once, each naming a display target
- [ ] `python3 tools/skill_payload_budget.py` and the behaviour suite pass (net bytes shrink)

#### Edge cases
- Skills whose display target differs per artifact (impl-guide vs impl-verify) name their own
  target; do not invent a shared default target.

#### Test scenarios
- **Integration:** behaviour tests (`tests/test_skill_behaviour.py`) green; budget re-record, if
  ceilings moved, lands once in IMPL-9 (runs last in this workstream).

#### Dependencies
- Blocked by: none. Blocks: IMPL-9 re-records measured figures after this card's byte changes.

---

### IMPL-4: Entry-point docs stop duplicating facts; version invariant gets a test

**Source:** `docs/audits/code-review-report-v10.md#CR-07`
**Severity/Priority:** ⚠️ medium
**Workstream:** G — Entry-point docs & version test (Round 2)
**Reasoning tier:** standard — the >3-file threshold is crossed only by parallel doc-list edits of
one shared fact; no cross-module reasoning. Recorded here deliberately (spirit over letter).

#### Context
`AGENTS.md:70` hardcodes "Current version: `5.3.0`" while `version.txt` is 5.5.1 — the duplicated
fact has drifted two further releases since the audit measured 5.4.0. AGENTS.md's quality-gates
list omits `npm run format:check`/`lint`; CLAUDE.md/README gate lists omit the ShellCheck and
npm-audit-policy steps CI runs. No test derives the version-copies invariant.

#### What to do
1. Replace the AGENTS.md version line with a pointer to `version.txt` (no literal number).
2. Complete all three gate lists against the single source of truth — what
   `.github/workflows/tests.yml` actually runs at that moment (Round 2, so after IMPL-15 adds the
   coverage step and IMPL-1 lands). A `./check.sh` runner is rejected: a new mechanism where two
   honest lists plus a drift test suffice.
3. Add `tests/test_version_consistency.py` (~10 lines): `version.txt` == newest CHANGELOG entry ==
   CLAUDE.md Current-state version, and AGENTS.md contains **no** literal semver — assert the
   absence, so the invariant (one home for the fact) is what the test derives, not today's value.

#### Scope
- Files: `AGENTS.md`, `CLAUDE.md`, `README.md`
- New files: `tests/test_version_consistency.py`

#### Definition of Done
- [ ] No literal toolkit semver in AGENTS.md; gate lists match tests.yml
- [ ] New test red when any copy drifts (verified by a scratch mutation), green on the tree
- [ ] Full Python suite green

#### Edge cases
- CHANGELOG heading format `## [x.y.z] - date` — parse the newest heading only.
- The post-impl version bump updates version.txt + CHANGELOG + CLAUDE.md together; the test is
  exactly what keeps that trio honest.

#### Test scenarios
- **Unit:** mutate one copy in a temp tree → test fails naming the divergent file.

#### Dependencies
- Blocked by: IMPL-15 (gate list must include the new coverage gate), IMPL-1, IMPL-2, IMPL-14
  (final gate semantics). Blocks: nothing.

---

### IMPL-5: Area 24 back into both review flows; cluster split gets one home

**Source:** `docs/audits/code-review-report-v10.md#CR-09`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Skill-doc single authority
**Reasoning tier:** standard

#### Context
`redo-code-review/SKILL.md:53` (execution strategy) and `latest-changes-review/SKILL.md:87`
(relevance table) both say LLM areas "18-23" while `references/review-areas.md` and
extended-code-review define 18-24 — area 24 (Output Language) is silently dropped from redo's
split and latest-changes' routing.

#### What to do
1. Fix both occurrences to 18-24.
2. Make the canonical cluster split live once in `references/review-areas.md` (a short block:
   1-4 / 5-8 / 9-13 / 14-17 / 18-24), and have redo-code-review, latest-changes-review, and
   extended-code-review cite it instead of restating the ranges.
3. Pin it in `tests/test_skill_behaviour.py`: every area-range token the three review skills
   document must cover 1..N with no gap, where N derives from `review-areas.md`'s own area count —
   derive the guard from the invariant, not from today's constant 24.

#### Scope
- Files: `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`,
  `extended-code-review/SKILL.md`, `references/review-areas.md`, `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] No "18-23" remains outside historical `docs/`
- [ ] The range test is red under a scratch reintroduction of 18-23, green on the tree
- [ ] Behaviour suite + payload budget green

#### Edge cases
- Area clusters used in prose examples ("e.g., agent 5: areas 18-24") count as documented ranges —
  the test's extraction must see them.

#### Test scenarios
- **Unit:** range extraction over the three skills; gap → failure naming the skill and range.

#### Dependencies
- Blocked by: none. Blocks: IMPL-9 (byte re-record last).

---

### IMPL-6: Close the typechange and symlink immutability bypasses

**Source:** `docs/audits/code-review-report-v10.md#CR-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — Integrity guard & lifecycle contract
**Reasoning tier:** standard

#### Context
A committed file→symlink typechange bypasses immutability: `git diff` reports type `T`, excluded by
`--diff-filter=AMDR` (`references/finding_guard.py:475`), so a committed artifact's effective
content becomes the unguarded symlink target — mutable forever with green checks. Probe-verified.
This is the same invariant class as CR-01, whose fix (`--no-renames`, one line above) is the
pattern to sit beside.

#### What to do
1. Extend the filter to `AMDRT` in `_changed_paths`, with a docstring line saying why `T` matters
   (mirroring the `--no-renames` docstring).
2. Reject symlinked artifacts at discovery: in `_discover` (`references/finding_guard.py:319`),
   a `path.is_symlink()` under the guarded dirs is a fail-closed ERROR naming the path.
3. Two-sided regression tests beside the committed-rename tests, **each red when only its own half
   reverts** — the recorded narrow-guard lesson: (a) committed typechange vs pre-change base →
   exit 1; (b) symlinked artifact in the worktree → discover error. Verify both revert-checks in
   scratch copies and record the red/green counts.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] Committed file→symlink typechange vs pre-change base fails naming the artifact
- [ ] A symlinked artifact fails discovery loudly even with no base
- [ ] Reverting each half independently reddens exactly its own test(s); counts recorded
- [ ] Full Python gates green; live corpus derivation unchanged (same findings/cards counts)

#### Edge cases
- Symlink→file typechange (the reverse direction) — `T` covers both; assert at least the
  file→symlink direction and state the other in the docstring.
- A symlink pointing at byte-identical content is still rejected — the target is unguarded.

#### Test scenarios
- **Unit:** scratch-repo CLI fixtures in the style of the rename tests.
- **Integration:** `check --base HEAD` on the live repo unchanged.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-7: Fail fast on a nonexistent `--root`

**Source:** `docs/audits/code-review-report-v10.md#CR-20`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — Integrity guard & lifecycle contract
**Reasoning tier:** economy

#### Context
`check --root /nonexistent` (or a file path) prints the no-HEAD warning and `ok (0 findings,
0 cards)`, exit 0 — a typo in CI silently disables the whole gate
(`references/finding_guard.py:655` resolves the root without validating it).

#### What to do
After `args.root.resolve()`, error out (non-zero, ERROR line naming the resolved path) when the
root is not an existing directory — for both `check` and `open`. An existing empty directory
outside Git keeps today's documented warn-and-exit-0 behavior.

#### Scope
- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`

#### Definition of Done
- [ ] Nonexistent path and file-as-root both exit non-zero with a path-naming ERROR, for `check`
      and `open`
- [ ] Existing empty dir outside Git: unchanged behavior (test pins it)
- [ ] Full Python gates green

#### Edge cases
- Relative `--root` resolving to a valid directory stays accepted.

#### Test scenarios
- **Unit:** three CLI cases above.

#### Dependencies
- Blocked by: none (same workstream as IMPL-6; either order).

---

### IMPL-8: Name the HAND-nn boundary explicitly

**Source:** `docs/audits/code-review-report-v10.md#CR-13`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — Integrity guard & lifecycle contract
**Reasoning tier:** standard

#### Context
`references/conversion-review-modes.md:14,45` gives handoff gaps stable `HAND-nn` IDs with statuses
that "carry forward across report versions", yet HAND has no prefix in `FINDING_TOKEN`, no Scope
requirement, no retention check — a dropped handoff gap is invisible to `check`/`open`. The report
offers two remedies. **Decision embedded here (flagged in triage):** document the boundary, do not
build machinery. The repo's own rule — add machinery only after a measured failure the checker
cannot expose — decides it: zero committed reports carry HAND rows today (verify by grep), and HAND
statuses use a different vocabulary than verification outcomes, so tracking them means a new
parser, new closure semantics, new tests, all guarding an unexercised path.

#### What to do
1. In `conversion-review-modes.md`, add a short explicit paragraph: HAND-nn identities sit outside
   the automated no-loss guarantee; carry-forward is reviewer procedure enforced by the next
   PROTOTYPE-mode audit copying every still-open row; name the escalation trigger — the first real
   report that measurably drops a HAND row converts this decision into guard-vocabulary work.
2. In `review-lifecycle.md` ("Guarantee and boundary"), add one line naming HAND-nn as a documented
   exclusion, so the contract and the modes file agree.
3. Verify by grep that no committed `docs/audits/` report carries HAND rows; record the result.

#### Scope
- Files: `references/conversion-review-modes.md`, `references/review-lifecycle.md`

#### Definition of Done
- [ ] Both files state the same boundary and the same escalation trigger
- [ ] Grep result (no live HAND rows) recorded in the impl report
- [ ] `finding_guard check` and full gates green

#### Edge cases
- The lifecycle line must not weaken the guarantee wording for tracked prefixes — it narrows scope
  explicitly, nothing else.

#### Test scenarios
- **Integration:** behaviour/contract suites green (documentation-only change).

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-9: Make the mandatory-path classifier honest, then re-record the figures

**Source:** `docs/audits/code-review-report-v10.md#CR-05`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Skill-doc single authority
**Reasoning tier:** standard

#### Context
`mandatory_references` (`tests/test_skill_behaviour.py:214-226`) splits sentences with
`(?<=[.!?])\s+`, which fails after `.**` (period inside bold), merging a conditional clause into an
unconditional `Read references/review-areas.md` mention — latest-changes-review measured 20,828 B
vs ≥32,652 B real (−36%). That falsifies the module's "upper bound" claim; the miss is silent
because the family ceiling still covers the true cost.

#### What to do
1. Strip markdown emphasis markers before sentence-splitting; classify imperative "Read X"
   sentences as mandatory per the module's own docstring intent.
2. Re-record `measured_max_bytes` in `tests/fixtures/skill-behaviour/context-budget.json` — once,
   after every other Workstream C card has landed its byte changes (this card runs last in C).
3. State both error directions in the module docstring (where it can still under- and over-count,
   and why the recorded figures are a checked approximation, not ground truth).

#### Scope
- Files: `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/context-budget.json`

#### Definition of Done
- [ ] latest-changes-review's measured figure includes its unconditional review-areas read
      (direction assertion, not a byte constant)
- [ ] Figures re-recorded post-classifier-fix and post-C-doc-edits; suite green
- [ ] Docstring names both error directions

#### Edge cases
- Emphasis stripping must not merge list items — the block/list logic above the splitter stays
  authoritative.

#### Test scenarios
- **Unit:** a fixture sentence with `.**` boundary followed by an imperative Read classifies as
  mandatory.

#### Dependencies
- Blocked by: IMPL-3, IMPL-5, IMPL-11, IMPL-12, IMPL-13 (all C-doc byte changes land first).

---

### IMPL-10: Release tags exist again; impl-save hygiene matches its mandate

**Source:** `docs/audits/code-review-report-v10.md#CR-08`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Skill-doc single authority
**Reasoning tier:** standard

#### Context
The bump flows read `v*` tags no step creates: tags stop at v4.1.0 while version.txt is 5.5.1, so
session-wrap-up's "commits since the tag" assessment (its Version check step 2-3) is wrong by five
releases. 59 stale `impl-save/*` tags linger although `references/runtime-execution.md` mandates
post-merge deletion.

#### What to do
1. Add a `git tag v{version}` step to both bump procedures — `start-impl/SKILL.md` (version bump
   section, after the bump commit) and `session-wrap-up/SKILL.md` (Version check flow, after the
   approved bump commit) — so the tag the assessment reads is the tag the bump writes.
2. Tag the current release: locate the commit where version.txt became 5.5.1
   (`git log -S "5.5.1" -- version.txt`) and tag it `v5.5.1`. **No backfill of the seven older
   versions** (triage decision — no consumer, CHANGELOG covers history).
3. `impl-save/*`: list the 59 tags with their commits into the impl report as evidence, verify each
   is a merged/abandoned round remnant, delete them, and add one line to `runtime-execution.md`'s
   merge procedure blessing a start-of-round sweep of leftovers (covers rounds that crash before
   cleanup).

#### Scope
- Files: `start-impl/SKILL.md`, `session-wrap-up/SKILL.md`, `references/runtime-execution.md`;
  repo tag state (`v5.5.1`, `impl-save/*` deletions)

#### Definition of Done
- [ ] Both bump procedures create the tag they later read
- [ ] `git tag -l 'v*' --sort=-version:refname | head -1` → `v5.5.1`
- [ ] Zero `impl-save/*` tags remain; the evidence list is in the impl report
- [ ] runtime-execution.md documents the sweep; gates green

#### Edge cases
- Tags are local-only until pushed — do not push; note in the impl report that the operator
  decides tag pushing.

#### Test scenarios
- **Integration:** wrap-up's documented tag query returns the current release.

#### Dependencies
- Blocked by: none. Blocks: IMPL-9 (byte re-record last).

---

### IMPL-11: Wire the untrusted-content boundary into the two highest-exposure readers

**Source:** `docs/audits/code-review-report-v10.md#CR-10`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Skill-doc single authority
**Reasoning tier:** standard

#### Context
`references/untrusted-content.md` names "a vault another agent wrote" as in-scope exposure, yet
vault-review (reads 10k+ bot-written notes with ingested mail/web content) and brain-memory (same
vault plus MCP results) never reference it. The wired five cite it in their preamble
(`conversion-review/SKILL.md:13` pattern).

#### What to do
1. Add the citation to `vault-review/SKILL.md` (PREPARATION, before the first vault read) and
   `brain-memory/SKILL.md` (RECALL — covering vault reads and MCP search results), following the
   wired-five preamble pattern.
2. **Decision: open-threads gets it too** when scanning repositories other than the current one —
   one conditional line in `open-threads/SKILL.md`; foreign-repo reports are exactly "content it
   did not author".

#### Scope
- Files: `vault-review/SKILL.md`, `brain-memory/SKILL.md`, `open-threads/SKILL.md`

#### Definition of Done
- [ ] All three cite `references/untrusted-content.md` at the named positions
- [ ] Payload budget + behaviour suite green (re-record rides IMPL-9 if ceilings move)

#### Edge cases
- brain-memory SAVE needs no citation — it writes; RECALL reads.

#### Test scenarios
- **Integration:** behaviour suite green.

#### Dependencies
- Blocked by: none. Blocks: IMPL-9 (byte re-record last).

---

### IMPL-12: Wire the Polish output profile into its three writing surfaces

**Source:** `docs/audits/code-review-report-v10.md#CR-11`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Skill-doc single authority
**Reasoning tier:** standard

#### Context
`references/polish-output-profile.md` declares itself governing for vault session records and
`/goal` condition templates, yet no executing skill loads it (only `repo-language-policy.md` links
it), and `references/goal-loop.md:95` violates it ("ważoną liczbę otwartych findings" — the
profile's own example demands `ustaleń`).

#### What to do
1. Reference the profile from `brain-memory/SKILL.md` SAVE ("How to write it" area),
   `session-wrap-up/SKILL.md` Phase 3c, and `references/goal-loop.md` where the Polish condition
   template is introduced.
2. Fix the goal-loop template's prose tokens against the profile's whitelist rule (`findings` →
   `ustaleń` and any sibling violations found in a sweep of the template); keep genuine literals —
   commands, IDs, exact machine states — verbatim.

#### Scope
- Files: `brain-memory/SKILL.md`, `session-wrap-up/SKILL.md`, `references/goal-loop.md`

#### Definition of Done
- [ ] Three inbound references exist; goal-loop's Polish template passes the profile's
      rendered-prose rule on manual review
- [ ] Payload budget + behaviour suite green

#### Edge cases
- Do not translate protocol literals inside the template (state names, slash commands, IDs).

#### Test scenarios
- **Integration:** behaviour suite green.

#### Dependencies
- Blocked by: none. Blocks: IMPL-9 (byte re-record last).

---

### IMPL-13: Polish routing triggers and an honest false-positive guard

**Source:** `docs/audits/code-review-report-v10.md#CR-12`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Skill-doc single authority
**Reasoning tier:** high

#### Context
Measured with the repo's own matcher: six skills (impl-verify, product-review, session-wrap-up,
kickstart, learn-project, redo-code-review) carry no Polish triggers and lose Polish briefs to
brain-memory/extended-code-review. The false-positive guard
(`tests/test_skill_behaviour.py:368-388`) checks only curated per-brief forbidden lists —
brain-memory already claims the "full code review" brief at 0.55 ≥ 0.5 while the suite stays green.

#### What to do
1. Add Polish trigger phrases to the six descriptions, mirroring the bilingual pattern of
   extended-code-review/latest-changes-review ("przegląd…", "audyt…" style, natural operator
   phrasing).
2. Ensure ≥1 Polish brief per family in `tests/fixtures/skill-behaviour/routing-briefs.json`.
3. Redesign the false-positive assertion to run over **all** non-expected skills per brief, with
   explicit per-brief allowances where a secondary match is acceptable — the measured brain-memory
   case must fail under the old descriptions and pass under the new ones (verify both directions in
   a scratch run and record it).

#### Scope
- Files: six SKILL.md descriptions, `tests/fixtures/skill-behaviour/routing-briefs.json`,
  `tests/test_skill_behaviour.py`

#### Definition of Done
- [ ] Every family has a Polish brief routing to its expected skill
- [ ] The all-skills guard is red on the pre-change descriptions (scratch-verified, recorded) and
      green on the new ones
- [ ] Payload budget green (descriptions grow — verify per-file targets hold)

#### Edge cases
- Allowances must be per-brief and named — a global tolerance would recreate the curated-list gap.
- Description growth counts against the 1024-char frontmatter conventions if any (follow existing
  description lengths).

#### Test scenarios
- **Unit:** matcher scores for the six Polish briefs; all-skills sweep with allowances.

#### Dependencies
- Blocked by: none. Blocks: IMPL-9 (byte re-record last).

---

### IMPL-14: Full-inventory Node coverage ratchet

**Source:** `docs/audits/code-review-report-v10.md#CR-16`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Node quality inventory
**Reasoning tier:** high

#### Context
The ratchet floors only 7 of ~13 executable files: comments.js (1,403 LOC, 68.5%),
build-usecases.js (31.1%) and siblings unfloored, and refresh.js (366 LOC) absent from the
coverage report entirely — no test loads it, invisible at 0%. A file the ratchet cannot see is the
sweep-lists-only-clean-files failure class the repo has already recorded twice.

#### What to do
1. Derive the executable inventory from disk (all repo `.js` under `design-prototype/tools/`,
   explicitly excluding config (`eslint.config.js`) and `test/**`), and make
   `quality/check-node-coverage.js` fail when a disk file is missing from `required_files` — the
   invariant is "nothing on disk escapes the ratchet", not today's file list.
2. Add a seam test that loads `refresh.js` (its orchestration seam — smoke-level is enough to make
   it visible to coverage) in a new test directory that no other workstream owns.
3. Floor **every** inventory file at its current measured value (ratchet, not aspiration).
4. **Out of scope (triage decision):** the comments.js split stays deferred tech debt — do not
   start it here.

#### Scope
- Files: `design-prototype/tools/quality/check-node-coverage.js`,
  `design-prototype/tools/quality/executable-quality-baseline.json`
- New files: one refresh seam test under `design-prototype/tools/test/` (own subdirectory)

#### Definition of Done
- [ ] `npm run test:coverage` green with the full inventory floored
- [ ] Removing any file's entry from `required_files` → checker red (revert-check recorded)
- [ ] A scratch extra `.js` dropped into tools/ → checker red (disk-vs-baseline rule works)
- [ ] refresh.js appears in the coverage report with a floor

#### Edge cases
- Files legitimately excluded (config, tests) are named in one explicit list inside the checker —
  additions to that list are visible in review.

#### Test scenarios
- **Unit:** checker's disk-sweep rule against a temp directory fixture.
- **Integration:** full `npm run test:coverage` on the real tree.

#### Dependencies
- Blocked by: IMPL-2 (same baseline file; deletion first). Blocks: IMPL-21 (checker stable before
  helper extraction).

---

### IMPL-15: Python coverage floor for the integrity gate

**Source:** `docs/audits/code-review-report-v10.md#CR-17`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — Python gates
**Reasoning tier:** standard

#### Context
No Python coverage measurement exists locally or in CI, while the 635-LOC `finding_guard.py` is
exactly the "meaningful business logic" the repo's Tier-2 guidance says must be measured —
asymmetric with the Node ratchet. **Mutation testing is excluded by triage decision** (the report
itself marks it optional).

#### What to do
1. Add `coverage` to the dev extras (match the existing range-pin style of ruff/mypy — consistency
   with CR-45's open question is noted, not solved here).
2. In `.github/workflows/tests.yml` (and as a documented local command):
   `coverage run -m unittest discover -s tests -t .` followed by scoped floors —
   `coverage report --include='references/finding_guard.py' --fail-under=<measured>` and an
   aggregate floor for `tools/`. Record measured current values as the initial floors (ratchet).
3. Keep runtime proportionate — one coverage run replacing the plain unittest step, not an
   additional full run.

#### Scope
- Files: `pyproject.toml`, `.github/workflows/tests.yml`

#### Definition of Done
- [ ] CI fails when finding_guard coverage drops below the recorded floor (scratch-verified by
      excluding a test file; recorded)
- [ ] Floors equal measured values at implementation time, stated in the impl report
- [ ] Full gates green locally and the workflow syntax validates

#### Edge cases
- `coverage` must not change unittest selection semantics — same discovery arguments.

#### Test scenarios
- **Integration:** CI dry-run equivalent locally (the exact commands from the workflow).

#### Dependencies
- Blocked by: none (same workstream as IMPL-1). Blocks: IMPL-4 (gate lists document this step).

---

### IMPL-16: A successful apply exits 0

**Source:** `docs/audits/code-review-report-v10.md#CR-19`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — Shell setup/install hardening
**Reasoning tier:** economy

#### Context
`brain-memory/setup/setup.sh` ends with `[ "$HAS_CODEX" = true ] && note …` as the final command of
the apply branch — a fully successful claude-only `--apply` exits 1 (probe-verified). Any
`$?`-checking caller sees a false failure.

#### What to do
Convert the trailing short-circuit into an explicit `if …; fi` (or end the script with `exit 0`
after the branch), so the last command's status no longer leaks. Add a minimal regression test:
claude-only fixture home, `setup.sh --apply --skip-mcp --target-home <tmp>`, assert exit 0.

#### Scope
- Files: `brain-memory/setup/setup.sh`, plus the test file this workstream uses for setup contracts

#### Definition of Done
- [ ] Claude-only `--apply` exits 0 (test); codex-present path unchanged
- [ ] ShellCheck at the repo's severity stays green

#### Edge cases
- The dry-run (no `--apply`) branch keeps its behavior.

#### Test scenarios
- **Unit:** the exit-code test above (may later fold into the IMPL-17 harness).

#### Dependencies
- Blocked by: none. Blocks: IMPL-17 asserts exit codes on top of this fix (same agent, this first).

---

### IMPL-17: Contract tests for the mutating setup paths

**Source:** `docs/audits/code-review-report-v10.md#CR-18`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — Shell setup/install hardening
**Reasoning tier:** high

#### Context
The riskiest shipped shell code — awk/jq merges in `brain-memory/setup/setup.sh:187-355` that
rewrite the user's CLAUDE.md/AGENTS.md/settings.json — has zero automated tests, while the
read-only doctor path has 14 (`tests/test_brain_memory_contract.py` is the harness style to
follow). Every needed seam exists: `--target-home`, `--skip-mcp`, `--apply`.

#### What to do
1. Build fixture homes: fresh (no configs), marked (previous install present), foreign (user
   content that must survive), inconsistent (partial install).
2. Drive `setup.sh --apply --skip-mcp --target-home <fixture>` and assert: idempotence (second
   apply produces no diff), backups created where documented, refusal paths refuse, marker-section
   merges preserve user content outside markers, settings.json merge preserves foreign keys.
3. Include install.sh's foreign-symlink ownership guard (foreign valid link untouched) in the same
   harness sweep — it shares the fixture-home approach.
4. Place tests beside the doctor tests (extend `tests/test_brain_memory_contract.py` or a sibling
   `tests/test_brain_memory_setup_contract.py` — executor's call; this workstream owns both).

#### Scope
- Files: `tests/test_brain_memory_contract.py` or new sibling; fixture material under
  `tests/fixtures/brain-memory/`
- New files: setup-contract test module and fixtures

#### Definition of Done
- [ ] The four fixture-home scenarios run in the suite; idempotence, backup, refusal, and
      preservation assertions all present
- [ ] A deliberate scratch mutation of the merge logic (e.g., dropping the marker check) reddens
      the harness (recorded)
- [ ] Suite runtime stays proportionate (target: a few seconds, no network, `--skip-mcp` always)

#### Edge cases
- Never touch the real `$HOME` — every path flows through `--target-home`.
- awk/jq availability: skip cleanly with a named reason if jq is absent (mirror doctor-test
  conventions).

#### Test scenarios
- **Unit/contract:** as above.
- **Integration:** full Python suite green.

#### Dependencies
- Blocked by: IMPL-16 (exit-code fix precedes exit-code assertions). Blocks: IMPL-21 (refactor
  runs under these tests).

---

### IMPL-18: The moved-repo remedy actually recovers

**Source:** `docs/audits/code-review-report-v10.md#CR-21`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — Shell setup/install hardening
**Reasoning tier:** standard

#### Context
`install.sh:66-74` skips any existing symlink whose target lies outside the current repo — but
after the repo moves, every stale link points at the **old** path, fails the ownership prefix, and
is skipped as "belongs to another location"; uninstall can't clean them either. The documented
remedy ("rerun ./install.sh") measurably does not recover. Probe-verified.

#### What to do
1. Treat a **dangling** symlink (readlink target does not exist) as safely replaceable during
   install, regardless of ownership prefix — a dangling link protects nothing, and the moved-repo
   case is exactly this. Keep refusing foreign **valid** links; keep the message for those, and
   improve the dangling-case message to say what was replaced and why.
2. Test both: moved-repo simulation (link at old nonexistent path → replaced), foreign valid link
   (→ untouched) — in the workstream's harness.

#### Scope
- Files: `install.sh`, plus this workstream's test module

#### Definition of Done
- [ ] Moved-repo fixture: rerun install → link repaired, exit 0
- [ ] Foreign valid link untouched (regression pinned)
- [ ] ShellCheck green; CLAUDE.md's moved-repo gotcha still accurate (update its wording if the
      behavior text changed)

#### Edge cases
- A dangling link whose target is *inside* the current repo (deleted skill) — also replaceable by
  the same rule.

#### Test scenarios
- **Unit/contract:** the two fixture cases.

#### Dependencies
- Blocked by: none (same workstream; run after IMPL-17's harness exists or bring the fixtures with
  this card — coordinate within the agent).

---

### IMPL-19: Image links survive a relative render directory

**Source:** `docs/audits/code-review-report-v10.md#CR-22`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — Prototype render
**Reasoning tier:** economy

#### Context
`ensureImageLink` (`design-prototype/tools/render.js:454-458`) creates the `images` symlink with
`state.path.join(directory, 'images')` — with a relative directory argument (the documented
invocation) the link target resolves against the link's parent, producing a dangling link and
silently broken images. Probe-verified; absolute paths work.

#### What to do
Resolve the target absolutely — `state.path.resolve(directory, 'images')` — and add a seam test
calling the render path with a **relative** directory, asserting the created link resolves
(`existsSync` through the link). The injected `state.fs`/`state.path` seams make this a cheap unit
test.

#### Scope
- Files: `design-prototype/tools/render.js`
- New files: one seam test under `design-prototype/tools/test/frames/` (or the render tests' home)

#### Definition of Done
- [ ] Relative-directory render produces a resolving images link (test red on the old join —
      revert-check recorded)
- [ ] `npm run test`, coverage ratchet, lint, format green

#### Edge cases
- Existing link present → function still returns early (unchanged fast path).

#### Test scenarios
- **Unit:** relative-dir seam test; absolute-dir case stays green.

#### Dependencies
- Blocked by: none. Blocks: nothing.

---

### IMPL-20: An executable verification path for the `.fig` export

**Source:** `docs/audits/code-review-report-v10.md#CR-23`
**Severity/Priority:** ⚠️ medium
**Workstream:** H — Fig export verification (Round 2)
**Reasoning tier:** high

#### Context
`generate-fig.js:93-98` hard-refuses without a schema donor, and no donor or `.fig` fixture ships —
the flagship "opens in Figma" hop has no executable verification anywhere in the repo. The audit's
functional exercise proved the round trip with a hand-built synthetic donor, so a committed one is
feasible. **Triage decision embedded:** donor-fixture route, plus the real-Figma import documented
as a manual acceptance step (both halves of the report's recommendation).

#### What to do
1. Build a minimal schema-only synthetic donor the way the audit exercise did (schema chunk only,
   no design content). Commit it **base64-encoded as a text fixture** — the tree is deliberately
   binary-free (area 16 ✅), and the test can decode to a temp file before running.
2. Add a Node test (plain `node --test`, own subdirectory — no tests.yml change needed, CI already
   runs `npm run test`): decode fixture → `generate-fig` on a tiny frame dump → `decode`/`inspect`
   the output → assert container magic, chunking, and node-change count invariants.
3. Document in `design-prototype/SKILL.md` that "opens in real Figma" remains a **manual acceptance
   step** with the donor-bootstrap instructions (`unzip -o -j <file>.fig canvas.fig`), and that the
   committed donor only proves the container/schema path.
4. **Fallback (objective):** if a synthetic schema-only donor cannot satisfy `generate-fig`'s
   donor validation without embedding real Figma-exported bytes, stop at the documentation half,
   state why in the impl report, and leave the fixture out — do not commit real-export content.

#### Scope
- Files: `design-prototype/SKILL.md`
- New files: base64 donor fixture + export round-trip test under `design-prototype/tools/test/`
  (own subdirectory)

#### Definition of Done
- [ ] `npm run test` exercises generate-fig end-to-end via the committed donor (or the documented
      fallback is in force with its reason recorded)
- [ ] No binary file enters the tree; ratchet/lint/format green (new test dir excluded from the
      IMPL-14 disk rule by its `test/**` exclusion)
- [ ] SKILL.md names the manual acceptance step explicitly

#### Edge cases
- The donor must be regenerable — commit the generator note (how it was built) beside the fixture.

#### Test scenarios
- **Integration:** the round-trip test above; existing generate-fig refusal tests stay green.

#### Dependencies
- Blocked by: IMPL-14 (stable disk-inventory rule first), IMPL-2 (quality dir settled). Blocks:
  nothing.

---

### IMPL-21: One definition point for sync-coupled sibling logic

**Source:** `docs/audits/code-review-report-v10.md#CR-24`
**Severity/Priority:** ⚠️ medium
**Workstream:** I — Sibling dedup (Round 2)
**Reasoning tier:** high

#### Context
Sync-coupled duplication measured across siblings: MCP endpoint constants and expected-config
checks live in both `setup.sh` and `doctor.sh` (doctor validates exactly what setup writes —
divergence mis-reports silently); XDG resolution ×3, jq handler-removal ×4, `codex_binary` ×2;
the two Node quality checkers duplicate digest/path helpers. This runs in Round 2 deliberately:
IMPL-16/17's tests pin behavior first, so the refactor is verifiable.

#### What to do
1. Extract `brain-memory/setup/lib.sh` — endpoint constants, expected-config predicates, XDG
   resolution, jq helper-removal, codex-binary detection — sourced by setup.sh, doctor.sh,
   uninstall.sh. Scripts resolve lib.sh relative to their own real path (the directory travels as
   a unit). Behavior-preserving: doctor output on a fixture home is byte-identical before/after.
2. Diff the two Node quality checkers first; extract only the **actually duplicated** digest/path
   helpers into `design-prototype/tools/quality/evidence-utils.js`, required by both.
3. No behavior changes ride along — this card is extraction only.

#### Scope
- Files: `brain-memory/setup/{setup,doctor,uninstall}.sh`,
  `design-prototype/tools/quality/{check-node-coverage,check-npm-audit}.js`
- New files: `brain-memory/setup/lib.sh`, `design-prototype/tools/quality/evidence-utils.js`

#### Definition of Done
- [ ] Doctor output byte-identical on a fixture home pre/post refactor (recorded)
- [ ] Grep shows each extracted constant/helper defined exactly once
- [ ] Shell contract tests (IMPL-16..18), doctor tests, ShellCheck, `npm run test`,
      `test:coverage` (evidence-utils.js enters the IMPL-14 inventory with a floor), lint, format —
      all green

#### Edge cases
- `evidence-utils.js` is a new disk file — the IMPL-14 rule will demand a baseline entry; add one
  with measured values.
- uninstall.sh must keep working when lib.sh is the only survivor of a partial delete — guard the
  source with a clear error.

#### Test scenarios
- **Integration:** full shell + Node suites; fixture-home doctor byte-diff.

#### Dependencies
- Blocked by: IMPL-16, IMPL-17 (tests first), IMPL-14 (checker + baseline stable). Blocks: nothing.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Setup contract-test harness (fixture homes) | IMPL-17 | tests/ (beside doctor tests) | IMPL-16, IMPL-18, IMPL-21 (safety net) |
| Version-consistency drift test | IMPL-4 | tests/test_version_consistency.py | every future bump |
| Canonical cluster split (single home) | IMPL-5 | references/review-areas.md | redo-, latest-changes-, extended-code-review |
| Disk-derived full-inventory ratchet | IMPL-14 | quality/check-node-coverage.js | every future .js incl. IMPL-21's evidence-utils.js |
| Python coverage floor | IMPL-15 | .github/workflows/tests.yml | finding_guard.py, tools/ |
| Shared shell/Node helper homes | IMPL-21 | brain-memory/setup/lib.sh, quality/evidence-utils.js | setup/doctor/uninstall; both Node checkers |

Pattern-creating cards run before their users: IMPL-17 before IMPL-21 (Round 1 → 2), IMPL-14
before IMPL-20/21 (Round 1 → 2), IMPL-15 before IMPL-4 (Round 1 → 2).

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`
(tier calibration table included there; verification never runs below the implementation tier).
Each agent owns exactly the files listed for it; no path is owned by two agents in the same round.
`CHANGELOG.md`, `version.txt`, and CLAUDE.md's Current-state section stay with the orchestrator
(IMPL-4 owns only its named gate-list/AGENTS.md edits, in Round 2).

### Round 1 (parallel, 6 agents)
- **Agent 1 — Workstream A: Node quality inventory** — IMPL-2, IMPL-14 (in that order) — files:
  `design-prototype/tools/quality/**`, `design-prototype/tools/test/` (new refresh-seam subdir
  only), `tests/fixtures/review-findings/` (delete) — complexity: M — reasoning: economy → high
- **Agent 2 — Workstream B: Python gates** — IMPL-1, IMPL-15 — files: `pyproject.toml`,
  `.github/workflows/tests.yml` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: Skill-doc single authority** — IMPL-3, IMPL-5, IMPL-10, IMPL-11,
  IMPL-12, IMPL-13, then IMPL-9 **last** (single byte re-record after all C edits) — files: the 13
  SKILL.md files named in IMPL-3 + `open-threads/SKILL.md`, `references/{version-display,
  review-areas,runtime-execution,goal-loop}.md`, `tests/test_skill_behaviour.py`,
  `tests/fixtures/skill-behaviour/**`, repo tag operations (IMPL-10) — complexity: L — reasoning:
  high (IMPL-3, IMPL-13), standard (rest)
- **Agent 4 — Workstream D: Integrity guard & contract** — IMPL-6, IMPL-7, IMPL-8 — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py`,
  `references/{review-lifecycle,conversion-review-modes}.md` — complexity: M — reasoning:
  standard (IMPL-6, IMPL-8), economy (IMPL-7)
- **Agent 5 — Workstream E: Shell setup/install** — IMPL-16, IMPL-17, IMPL-18 (in that order) —
  files: `brain-memory/setup/setup.sh`, `install.sh`, `tests/test_brain_memory_contract.py` or new
  sibling, `tests/fixtures/brain-memory/**` — complexity: L — reasoning: economy → high → standard
- **Agent 6 — Workstream F: Prototype render** — IMPL-19 — files:
  `design-prototype/tools/render.js`, its seam test — complexity: S — reasoning: economy

### Round 2 (after Round 1, parallel, 3 agents)
- **Agent 7 — Workstream G: Entry-point docs & version test** — IMPL-4 — requires: Round 1 gate
  changes final — files: `AGENTS.md`, `CLAUDE.md` (gate list), `README.md`,
  `tests/test_version_consistency.py` — complexity: S — reasoning: standard
- **Agent 8 — Workstream H: Fig export verification** — IMPL-20 — requires: Workstream A —
  files: `design-prototype/SKILL.md`, donor fixture + export test (new subdir) — complexity: M —
  reasoning: high
- **Agent 9 — Workstream I: Sibling dedup** — IMPL-21 — requires: Workstreams A and E — files:
  `brain-memory/setup/**`, `design-prototype/tools/quality/*.js` — complexity: M — reasoning: high

### Round 3 (sequential) — Integration
- Full gate suite from CLAUDE.md (including the new coverage gates), `finding_guard.py check
  --root . --base HEAD`, cross-workstream consistency (gate lists vs actual gates, budget figures
  recorded once, no duplicate helper definitions), CHANGELOG + version bump per the start-impl
  procedure (operator approves the level), round commits per `references/runtime-execution.md`.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 6 parallel | 17 | S–L | economy–high per card | none |
| 2 | 3 parallel | 3 | S–M | standard, high | Round 1 |
| 3 | 1 sequential | integration | M | high | Round 2 |

## Handoff
- Source: `docs/audits/code-review-report-v10.md`
- Scope: `docs/audits/code-review-report-v10.md#{CR-04,CR-05,CR-06,CR-07,CR-08,CR-09,CR-10,CR-11,CR-12,CR-13,CR-14,CR-15,CR-16,CR-17,CR-18,CR-19,CR-20,CR-21,CR-22,CR-23,CR-24}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211.md`
