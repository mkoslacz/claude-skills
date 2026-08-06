# Implementation Guide — one push, one publication: replacing the refresh template's publishing architecture

**Source:** `docs/audits/operator-findings-20260806-2119.md`
**Generated:** 2026-08-06 21:58:00
**Commit:** `2dccb09` — guide written against this HEAD; a sibling round was still finishing in the same tree (see *Tree state at planning time*)
**Severity filter:** none — every finding becomes a card, down to 💡 low
**Toolkit version:** 6.1.0
**Goal mode:** not requested; this guide is normal mode and emits no goal-doc and no condition string

---

## Scope, and how it was triaged

Five findings, all in `docs/audits/operator-findings-20260806-2119.md`, all confirmed open by
`python3 references/finding_guard.py open --root .` at `2dccb09` (206 open refs in total). The
operator's brief and the report agree exactly; nothing was added or dropped in reconciliation.

**Five refs become four cards. No finding is proposed for rejection.** Every one of the operator's
nine explicit points and every clause of their Definition of Done maps onto a card DoD bullet; the
mapping is the table under *Where the operator's nine points land*, below.

| Finding | Severity | Card | Kind of work |
|---|---|---|---|
| `OP-01` | ⚠️ med. | IMPL-1 (template), IMPL-2 (skill text) | one publishing architecture, stated in two artifacts |
| `OP-02` | ⚠️ med. | IMPL-1 | permissions and the package contents the rewrite forces a decision on |
| `OP-03` | 💡 low | IMPL-1 (mechanism), IMPL-2 (stated contract) | the `.fig`'s delivery route |
| `OP-04` | ⚠️ med. | IMPL-3 | the shipped template's first contract test |
| `OP-05` | 💡 low | IMPL-2 | a migration route for prototypes already carrying the old template |

### Where I agree with the source report, and the one place I do not

The report argues that OP-01, OP-02 and OP-03 are one workflow rewrite and must not become three
cards in three rounds, "because that puts several agents in one YAML file — the merge case an
execution plan exists to prevent". **I agree, and IMPL-1 is that single rewrite.**

**I disagree that the split is clean along finding lines, and the guide is cut along file lines
instead.** OP-01 and OP-03 each have a *second* half that does not live in the YAML at all:
`SKILL.md:394` (the Pages source instruction), `:412-416` (the three loop guards), `:602` (the
"One round = one deploy" claim), and PHASE 9's `.fig` deliverable promise. OP-05 is *only*
`SKILL.md`. Grouping strictly by finding would put IMPL-1 and IMPL-2 both inside
`design-prototype/SKILL.md` — the same merge case, one file to the left. So:

- **IMPL-1 owns `design-prototype/templates/prototype-refresh.yml` and nothing else.** It is the
  architecture.
- **IMPL-2 owns `design-prototype/SKILL.md` and its byte-budget bookkeeping.** It is what the
  architecture says about itself, plus the migration route.
- Both cite the findings whose substance they carry, so no finding closes on a card that only
  addressed half of it. `OP-01` and `OP-03` are cited on **both** IMPL-1 and IMPL-2 deliberately:
  each half is genuinely a different artifact and neither is optional. Closure is an optimistic
  union, so a verifier marking one half `verified` while the other is `partial` **would** close the
  finding early — that risk is named here rather than hidden, and the mitigation is IMPL-3, whose
  tests read both artifacts and whose DoD requires the template and the skill text to describe the
  same architecture. A round where IMPL-1 lands and IMPL-2 does not leaves IMPL-3 red.

### Tree state at planning time

`git status` at `2dccb09` was **not clean**: a sibling agent was finishing `IMPL-8` of the
`…-2039` guide and held `start-impl/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json`
and `tests/test_runtime_execution_contract.py`. This guide plans none of those three files except
`context-budget.json`, which IMPL-2 must re-measure. **IMPL-2 must not start until that sibling
round is integrated**, or the two will write the same fixture. The execution plan states this as a
launch precondition rather than a hope.

### Subject recurrence (Step 1.6 gate)

The gate fires at three or more prior cycles on a subject, or at two prior cycles that each emitted
a fresh finding. **It does not fire here.**

| Subject | Prior cycles | What each one did | Gate |
|---|---|---|---|
| The refresh template's **publishing architecture** | 0 | The architecture was introduced by `bc1f901` (`prototype-stakeholder-loop-…-plan_20260728.md#IMPL-10`, "The push-triggered refresh workflow"). That is the cycle that *created* it, not a cycle that reviewed it. No finding in this repository has previously named the double publication, the branch write, or the Pages source | does not fire — first cycle |
| The refresh **template as an artifact** | 1 | `docs/impl-guides/code-review-report-v11-…-verify-report-20260805-0116.md#IV-03` asked for `REFRESH_ALLOW_PACKAGE_SCRIPTS: '1'` in the "Regenerate derived artifacts" step. It is **still open and unplanned** (`open` reports `no guide`), and the env var is absent from the template today | does not fire — one cycle, and about a different property |

**`IV-03` is out of this round's scope and stays open.** It is flagged because it touches the same
file: a later round planning it will collide with IMPL-1 if the two run concurrently, and IMPL-1's
edge cases forbid "helpfully" adding the env var, which would be unplanned work closing someone
else's finding without a card.

### The YAML-parser decision, and why it went the way it did

The report asks planning to settle this explicitly: *"A YAML contract test needs a YAML parser.
Check what this repository already has before adding a dependency… say which was chosen and why."*

**Chosen: parse the template with `pyyaml`, added to the existing `[project.optional-dependencies]
dev` extra — a test-only dependency, never a runtime one.**

The measurements behind that:

1. **A runtime dependency is not available at any acceptable price.**
   `tests/test_dependency_contract.py::DeclaredDependencyTests::test_the_runtime_dependency_list_is_the_single_one_this_story_covers`
   asserts `len(project.dependencies) == 1` — and its docstring says exactly why: README, `install.sh`
   and `finding_guard.py`'s own `ImportError` message are each written for one package, and
   `test_every_publisher_of_the_install_command_agrees` pins all three to the same single string. A
   second runtime dependency reddens two tests and rewrites the whole install story. For a *test*,
   that is not proportionate.
2. **The dev extra costs a local contributor nothing new.** The documented gate block's first
   command is `python3 -m coverage run --branch -m unittest discover`, and `coverage`, `ruff` and
   `mypy` are already dev-extra-only. Anyone who can run the documented gates has already installed
   `.[dev]`; CI already runs `python -m pip install -e ".[dev]"` (`.github/workflows/tests.yml:29`).
   The gate block itself does not change, so the byte-identical-in-four-places rule
   (`test_every_documented_gate_block_copy_is_identical`) is untouched.
3. **A text sweep cannot express the invariant the operator's DoD names.** `no git push in the
   template` is a statement about *every* `run:` string in *every* step of *every* job. A substring
   assertion enumerates the steps that exist today and says nothing about the one a later author
   adds — which is precisely finding shape 2 in `CLAUDE.md`'s list of guards that cannot fail ("a
   sweep listing only already-clean files"). Likewise `permissions` is a mapping, and
   `assertNotIn("contents: write", text)` passes on `contents: 'write'`, on a job-level block, and
   on a value split across a YAML anchor.

**Recorded and declined:** a purely text-level contract in the shape of
`tests/test_npm_audit_workflow_contract.py` (which asserts over text and parses nothing). It is the
right shape for pinning *step ordering in a file this repository controls and executes*; it is the
wrong shape for a template shipped byte-for-byte into repositories nobody here will read again.
IMPL-3 keeps text-level assertions where a literal string is the thing under test (the exact
`environment: github-pages` name, the exact include-list entries) and parses for everything
structural.

**The boundary must stay visible:** IMPL-3's DoD requires
`test_the_runtime_dependency_list_is_the_single_one_this_story_covers` to remain green **and
unedited**. That test is the marker separating "a package the checker needs to run" from "a package
the suite needs to test"; moving `pyyaml` across it later would be silent, so the test is the guard
against exactly that.

### Where the operator's nine points land

| Operator point | Card | DoD bullet |
|---|---|---|
| 1. one process `checkout → install → regenerate → package → upload-pages-artifact → deploy-pages` | IMPL-1 | DoD 1 |
| 2. no `git commit`, no `git push` to the published branch | IMPL-1 | DoD 2 |
| 3. minimal permissions `contents: read`, `pages: write`, `id-token: write` | IMPL-1 | DoD 3 |
| 4. changelog, use cases, previews and the `.fig` reach the published artifact at the current SHA, no second commit | IMPL-1 | DoD 4, DoD 6 |
| 5. build dependencies, above all `tools/node_modules`, never in the package | IMPL-1 | DoD 5 |
| 6. one consistent `.fig` contract, never an extra push | IMPL-1 (mechanism), IMPL-2 (stated) | IMPL-1 DoD 6, IMPL-2 DoD 3 |
| 7. `SKILL.md` repaired — PHASE 9, loop guards, workshop mode, GOTCHAS | IMPL-2 | DoD 1, 2, 4 |
| 8. migration instruction for existing prototypes | IMPL-2 | DoD 5 |
| 9. contract tests over the template | IMPL-3 | all |
| DoD: YAML validated in tests | IMPL-3 | DoD 1 |
| DoD: a test blocking reintroduction of the self-push | IMPL-3 | DoD 3 and its revert probe |
| DoD: documentation and template describe the same architecture | IMPL-3 | DoD 6 |
| DoD: "One round = one deploy" actually true | IMPL-1 + IMPL-2 | IMPL-1 DoD 2, IMPL-2 DoD 4 |
| DoD: all skill tests passing | IMPL-3 + Round 3 | integration |
| DoD: version bump described as an architecture repair | IMPL-4 | all |

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Artifact-based Pages publishing for generated prototypes (build → package → `deploy-pages`, no branch write) | IMPL-1 | `design-prototype/templates/prototype-refresh.yml` | IMPL-2, IMPL-3, every prototype the skill generates from now on |
| An explicit **include** list for a published package, never an exclude list | IMPL-1 | same file | IMPL-3's package assertions |
| A YAML-parsing contract test over a shipped template, with `pyyaml` as a test-only dependency | IMPL-3 | `tests/test_prototype_refresh_workflow_contract.py`, `pyproject.toml` | any future shipped-workflow template |
| An on-demand `references/design-prototype-publishing.md` for the migration route, kept off the mandatory invocation path | IMPL-2 | `references/` | `design-prototype/SKILL.md` PHASE 9 |

IMPL-1 creates the contract IMPL-2 describes and IMPL-3 asserts, so it lands first. The execution
plan reflects this.

---

### IMPL-1: One process publishes, and it never writes to the branch

**Source:** `docs/audits/operator-findings-20260806-2119.md#OP-01`, `docs/audits/operator-findings-20260806-2119.md#OP-02`, `docs/audits/operator-findings-20260806-2119.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — the shipped workflow
**Reasoning tier:** high

#### Context

`design-prototype/templates/prototype-refresh.yml` is copied byte-for-byte into every prototype the
skill publishes, so its architecture is the skill's architecture. Today it regenerates derived
artifacts and then commits and pushes them into the branch it was triggered from (`:85-88`), while
`SKILL.md:394` tells the operator to serve Pages from that same branch. One human push therefore
produces two publications, and no guard in the file touches the second one: `paths-ignore`,
`[skip ci]` and `concurrency` all guard the refresh workflow against re-triggering *itself*, and
classic branch-served Pages is GitHub's own `pages-build-deployment`, not an Actions workflow this
template can suppress.

`permissions: contents: write` (`:23-24`) exists only for the push. And because the workflow has
never published anything, it has never had to decide what a published package contains — the
checkout holds `.git` at full depth (`fetch-depth: 0`, `:38`) and `tools/node_modules` after
`npm ci` (`:48`).

This card replaces the architecture. Regenerate, assemble an explicitly listed package, upload it,
deploy it — one job chain, one trigger, one publication.

#### What to do

1. **Rewrite the trigger and permissions.** Keep `on: push: branches: [main]` and
   `workflow_dispatch`. Delete `paths-ignore` in full: nothing is committed any more, so it guards
   against a re-trigger that can no longer happen, and leaving dead guards is how the next reviewer
   files a finding about them. Replace the permission block with exactly `contents: read`,
   `pages: write`, `id-token: write` at workflow level, in one block.
2. **Keep the build steps that still earn their place.** `actions/checkout@v4` with
   `fetch-depth: 0` stays — `build-changelog.js` refuses a shallow history rather than publishing a
   truncated changelog that looks complete, and that is deliberate. `actions/setup-node@v4` with the
   `tools/package-lock.json` cache stays. `npm ci` in `tools` stays. `node tools/refresh.js` with
   `CHROME_PATH` stays, semantically unchanged.
3. **Assemble the package from an explicit include list**, into a staging directory outside the
   working tree (`${{ runner.temp }}/…`). Include: the screen HTML and the hub, the shared
   `proto.css` / `proto.js` and any comment-layer assets and `comments.config*.json` that exist,
   `changelog.json`, `usecases.built.json`, `docs/usecases.md`, `docs/usecases/**`, `preview-*.png`,
   and the generated `.fig`. **Never** include `.git`, `tools/`, `tools/node_modules`, `research/`,
   or dumps. An exclude list silently ships the next directory somebody adds; the report says so and
   this card obeys it. Entries that may legitimately be absent (use cases are opt-in) must not fail
   the step.
4. **Publish with the official actions:** `actions/upload-pages-artifact` pointed at the staging
   directory, then a `deploy` job with `environment: github-pages` carrying the deployment URL
   output, running `actions/deploy-pages`. Use the current majors of `configure-pages`,
   `upload-pages-artifact` and `deploy-pages` and confirm them before shipping — the ones current at
   planning time are `v5`, `v3` and `v4`, and a stale pin in a shipped template ages badly.
5. **Delete the whole "Commit regenerated artifacts" step**, including its
   `github.event.repository.fork == false && github.ref_protected == false` condition. That
   condition existed only to avoid a red job where the token cannot write; an artifact deploy has no
   such failure mode. Deleting it is deliberate and is recorded here so the next reviewer does not
   file it as a silent removal.
6. **Decide the concurrency group and say why in a comment.** The published-Pages convention is a
   single group with `cancel-in-progress: false`, so a queued deploy is not cancelled by the next
   push; the current file cancels in progress, which was right for a refresh job and is a different
   trade for a deploy job. Pick one and state the reason in the file.
7. **Keep the file's teaching comments.** They are read by every operator who receives a copy. The
   `fetch-depth: 0` comment stays; the loop-guard comment at `:10-11` goes with the guards.

Follow the pattern in: `.github/workflows/tests.yml` for step naming and `runner.temp` discipline;
GitHub's own artifact-based Pages workflow for the two-job build/deploy shape.

#### Scope

- Files: `design-prototype/templates/prototype-refresh.yml`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] **DoD 1 — one process.** The template contains exactly one publishing chain:
      checkout → setup-node → `npm ci` → `node tools/refresh.js` → assemble package →
      `upload-pages-artifact` → `deploy-pages`. No other job publishes anything.
- [ ] **DoD 2 — no branch write.** `grep -cE "git (commit|push)" design-prototype/templates/prototype-refresh.yml`
      returns **0** (it returns 2 today), and `git config user.name` / `user.email` are gone with
      the step that needed them.
- [ ] **DoD 3 — minimal permissions.** The file carries exactly one `permissions:` block, at
      workflow level, whose keys are exactly `contents: read`, `pages: write`, `id-token: write`,
      written verbatim as:
      `permissions:` / `  contents: read` / `  pages: write` / `  id-token: write`.
      The exact line `  contents: read` occurs **once** in the file — IMPL-1's revert probe depends
      on that uniqueness, and a second occurrence makes the probe ambiguous.
- [ ] **DoD 4 — the derived artifacts reach the package at the current SHA.** `changelog.json`,
      `usecases.built.json`, `docs/usecases.md`, `docs/usecases/**` and `preview-*.png` are named in
      the include list and are produced by `refresh.js` in the same job that packages them, so no
      second commit exists and the changelog's newest entry carries the triggering commit's real SHA.
- [ ] **DoD 5 — no build dependencies in the package.** The assembly step uses an **include** list,
      not an exclude list, and `.git`, `tools/`, `tools/node_modules` and `research/` appear in no
      include entry. `fetch-depth: 0` is still present.
- [ ] **DoD 6 — one `.fig` contract.** The generated `.fig` is an entry in the include list and
      therefore reaches a stable URL inside the published site. It is not uploaded as a separate
      workflow artifact with a retention window, and it is not pushed anywhere. (Route chosen:
      published-in-package. Recorded alternative, declined: `actions/upload-artifact` with a stated
      retention — a retention window expires, and the hub links a URL.)
- [ ] The exact step name `      - name: Assemble the published package` appears once, so IMPL-3 can
      assert against a name rather than a position.
- [ ] The step running the generator keeps `CHROME_PATH` and gains no new `env:` key. `IV-03` of
      `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md`
      is open, unplanned and about that step; do not close it here.
- [ ] Repository suite green **except** `tests/test_design_prototype_stakeholder_loop.py::PrototypeStakeholderLoopContractTests::test_refresh_workflow_keeps_all_loop_guards_and_full_history`,
      which asserts `contents: write` and the bot commit message and is therefore expected to fail
      until IMPL-3 replaces it in Round 2. **Do not edit that file** — it belongs to IMPL-3.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `design-prototype/templates/prototype-refresh.yml`
- **payload_old:**
  ```
    contents: read
  ```
- **payload_new:**
  ```
    contents: write
  ```
- **command:** `python3 -m unittest tests.test_prototype_refresh_workflow_contract`
- **predicted reddened set:** `PrototypeRefreshWorkflowContractTests::test_no_job_grants_write_access_to_repository_contents`
- **note:** the payload is the permissions line with its two-space YAML indent and no trailing
  content. The command is scoped to IMPL-3's module so the probe cannot pick up unrelated reds; the
  target is not on any skill's mandatory invocation path, so no byte-budget test is in the predicted
  set. The module exists only after IMPL-3 lands, so this probe runs in Round 3, not Round 1.

#### Edge cases

- **A prototype with no use cases.** `usecases.json` is opt-in; `refresh.js` reports the step as
  skipped and produces no `usecases.built.json` or `docs/usecases*`. The assembly step must treat
  those include entries as optional and still succeed.
- **A prototype with no `.fig` donor.** `tools/.schema/canvas.fig` is a committed donor and its
  absence already fails `refresh.js`. Do not add a second failure mode in packaging.
- **Pages not yet enabled in the receiving repository.** `deploy-pages` fails with a clear error;
  that is correct and better than a silent no-op. IMPL-2 documents the settings change.
- **A fork or a protected branch.** With no write, both are ordinary runs. The removed `if:` must
  not be replaced by a different guard.
- **Case sensitivity of `*.fig`.** The old commit step used `shopt -s nullglob` and a lowercase
  glob. Whatever the assembly step uses must not silently drop a `.FIG`.

#### Test scenarios

- **Unit:** IMPL-3's parse asserts the permission mapping, the absence of `git commit` / `git push`
  in every step of every job, the presence of `upload-pages-artifact` and `deploy-pages`, the
  `github-pages` environment, and that no include entry names `.git`, `tools`, `node_modules` or
  `research`.
- **Integration:** the template still parses as one document with a `jobs` mapping whose steps are
  lists of mappings, so a later structural assertion has something to walk.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2 (describes this architecture), IMPL-3 (asserts it), IMPL-4

---

### IMPL-2: The skill stops claiming three guards deliver one deployment, and tells existing prototypes how to move

**Source:** `docs/audits/operator-findings-20260806-2119.md#OP-01`, `docs/audits/operator-findings-20260806-2119.md#OP-03`, `docs/audits/operator-findings-20260806-2119.md#OP-05`
**Severity/Priority:** ⚠️ medium (OP-01), 💡 low (OP-03, OP-05)
**Workstream:** B — the skill's own text
**Reasoning tier:** high

#### Context

`design-prototype/SKILL.md` states the principle IMPL-1 makes true — "**One round = one deploy =
one regenerated `.fig`**" at `:602` — while `:394` instructs Pages from `main / root` and `:412-416`
tells the operator to keep three loop guards intact, describing them as what delivers that. After
IMPL-1 lands, every one of those sentences is false: there is no bot commit for `[skip ci]` to mark,
no generated output for `paths-ignore` to exclude from a trigger that no longer fires on it, and
Pages is served by the workflow rather than by the branch.

`OP-05` adds the half nobody has written yet: every prototype already published carries the old
template, and moving it is **not** a file copy. The operator must also change the Pages source from
branch to GitHub Actions, and a prototype whose settings still say `main / root` will keep
publishing from the branch while the new workflow uploads an artifact nobody serves — a silent
no-op that reads as a broken deploy.

**The binding constraint on this card is bytes, not prose.** `design-prototype` is the `design`
family maximum at **49,903 B** against a 51,000 B ceiling — **1,097 B of headroom** — and
`tools/skill_payload_budget.py` carries a `TARGET_EXEMPTIONS` entry recording **42,948 B** that goes
stale the moment the file's size changes. `CLAUDE.md` ranks the two available answers explicitly:
move detail off the mandatory path first, record a new ceiling only when the text *is* the
capability. The migration route is conditional detail by construction — it applies only to an
already-published prototype — so it belongs in an on-demand reference, in exactly the shape
`references/design-prototype-review-pages.md` already uses ("needed only when you publish it").

#### What to do

1. **Rewrite PHASE 9's publish instruction.** `:391-395` must tell the operator to set
   Settings → Pages → **Source: GitHub Actions**, not `main / root`. Say plainly that the workflow
   is the publisher.
2. **Rewrite the "Optional generated-artifact refresh" section.** Delete the three-loop-guards
   bullet list and every claim built on it. Replace it with what the new workflow actually is: one
   job chain that regenerates, packages and deploys; `contents: read` only; nothing committed. Carry
   over the two-valid-changelog-orders passage, corrected — without the workflow it is still two
   commits; with the workflow the changelog is built in the publishing job and committed nowhere.
3. **State the `.fig` contract.** PHASE 9 promises "one URL and one `.fig`". Say where the `.fig`
   now is: a stable path inside the published site, produced by the same run. That is `OP-03`'s
   missing sentence.
4. **Repair the two claims outside PHASE 9.** The WORKSHOP MODE bullet at `:602` keeps its wording
   but its parenthetical must stop implying a bot commit. The GOTCHAS row *"Refresh loops on its own
   commit | One of the trigger guards was removed | Keep `paths-ignore`, `[skip ci]` and
   `concurrency` together"* describes a failure mode that no longer exists — replace it with the one
   that does: the Pages source still set to a branch while the workflow uploads an artifact, whose
   symptom is a deploy that appears to succeed and changes nothing.
5. **Write the migration route** into a new on-demand `references/design-prototype-publishing.md`,
   cited from PHASE 9 in a **conditional** sentence so it stays off the mandatory invocation path
   (`mandatory_references()` in `tests/test_skill_behaviour.py` classifies by condition markers in
   the sentence and its heading/lead-in — read it before wording the citation). The route covers, in
   order: replace `.github/workflows/prototype-refresh.yml` with the new template; change
   Settings → Pages → Source to GitHub Actions; delete the generated artifacts that were previously
   committed, or leave them and know they are ignored; confirm the first run deploys once; and the
   symptom to expect if the settings change is skipped.
6. **Re-measure and reconcile the two byte records.** Update
   `tools/skill_payload_budget.py`'s `design-prototype` `TARGET_EXEMPTIONS` figure to the new live
   measurement, and re-measure every family into
   `tests/fixtures/skill-behaviour/context-budget.json`. If `design` breaches 51,000 B, **trim
   before re-flooring** — and if you re-floor anyway, say in the entry which text is the capability
   and could not move.

#### Scope

- Files: `design-prototype/SKILL.md`, `tools/skill_payload_budget.py`,
  `tests/fixtures/skill-behaviour/context-budget.json`
- New files: `references/design-prototype-publishing.md`
- Dependencies: none

#### Definition of Done

- [ ] **DoD 1 — the Pages source instruction is correct.** PHASE 9 names Source: GitHub Actions.
      `grep -n "main / root" design-prototype/SKILL.md` returns nothing.
- [ ] **DoD 2 — no surviving claim that the three guards deliver one deployment.**
      `grep -n "three loop guards\|\[skip ci\]\|paths-ignore" design-prototype/SKILL.md` returns
      nothing, and the GOTCHAS row about the refresh looping on its own commit is replaced by the
      Pages-source-mismatch row.
- [ ] **DoD 3 — the `.fig` contract is stated**, and names the same route IMPL-1 implements
      (published inside the site, not a retained workflow artifact, not a push).
- [ ] **DoD 4 — "One round = one deploy" reads as true.** The `:602` bullet's parenthetical no
      longer implies a bot commit.
- [ ] **DoD 5 — the migration route exists** at `references/design-prototype-publishing.md`, covers
      the workflow replacement **and** the repository-settings change **and** the silent-no-op
      symptom, and is cited from PHASE 9 in a sentence `mandatory_references()` classifies as
      conditional. `grep -n "migrat" design-prototype/SKILL.md` returns at least one match (it
      returns **0** today).
- [ ] PHASE 9 carries the exact sentence `The workflow publishes; it never pushes.` — IMPL-3 asserts
      it and IMPL-2's revert probe deletes it.
- [ ] `tests/test_design_prototype_stakeholder_loop.py::test_publishing_instructions_disclose_comment_privacy`
      stays green: the four comment-privacy sentences it asserts inside PHASE 9 must survive the
      rewrite verbatim.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with a `TARGET_EXEMPTIONS` figure equal to the
      live measurement, and `design-prototype/SKILL.md` remains under the 50,000 B hard cap.
- [ ] `tests/test_skill_behaviour.py::test_the_recorded_family_maximum_matches_a_live_remeasure`
      passes with `context-budget.json` re-measured; the `design` rationale records this round's
      delta and its cause.
- [ ] Repository suite green except the one stakeholder-loop assertion IMPL-3 replaces (same
      exception as IMPL-1). **Do not edit `tests/test_design_prototype_stakeholder_loop.py`.**
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `design-prototype/SKILL.md`
- **payload_old:**
  ```
  The workflow publishes; it never pushes.
  ```
- **payload_new:**
  ```
  ```
  (empty — the sentence is deleted)
- **command:** `python3 -m unittest tests.test_design_prototype_stakeholder_loop`
- **predicted reddened set:** `PrototypeStakeholderLoopContractTests::test_refresh_workflow_publishes_once_from_one_process_and_keeps_full_history`
- **note:** the command is **scoped to one module deliberately**. `design-prototype/SKILL.md` is the
  `design` family maximum, so an unscoped run also reddens
  `test_the_recorded_family_maximum_matches_a_live_remeasure` — the recorded gotcha where a
  prediction naming only the guard under test is incomplete and the runner reports a `mismatch`.
  Scoping is the better of the two documented ways out.

#### Edge cases

- **The 1,097 B headroom is real and small.** Deleting the three-guard bullet list and the
  `[skip ci]` passage buys back roughly 400–500 B; the replacement text is comparable in size. The
  migration route is the addition that will not fit, which is why it goes to a reference. Measure
  with `invocation_bytes('design-prototype')`, not by eye.
- **A conditional citation is a matter of sentence wording, not of intent.** An imperative
  "Read `references/design-prototype-publishing.md`" with no condition marker lands the whole file
  on the mandatory path and spends the headroom this card is trying to save.
- **`context-budget.json` is held by a sibling round at planning time.** Confirm it is integrated
  and the working tree is clean for that path before starting.
- Do not renumber phases. `test_new_phases_follow_phase_ten_without_renumbering_it` pins PHASE 10,
  11 and 12 and the section boundaries the whole suite slices on.

#### Test scenarios

- **Unit:** IMPL-3 asserts PHASE 9's Pages-source instruction, the exact sentence above, and the
  absence of the three retired guard names.
- **Integration:** the full byte-budget and family-ceiling gates pass on the re-measured tree.

#### Dependencies

- Blocked by: none for editing; **launch-blocked** on the sibling round holding
  `tests/fixtures/skill-behaviour/context-budget.json`
- Blocks: IMPL-3, IMPL-4

---

### IMPL-3: The shipped template gets its first contract test, and the self-push cannot come back

**Source:** `docs/audits/operator-findings-20260806-2119.md#OP-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — the guard
**Reasoning tier:** standard

#### Context

`grep -rln "prototype-refresh" tests/ design-prototype/tools/test/` returns exactly one file,
`tests/test_design_prototype_stakeholder_loop.py`, which reads the template as text for unrelated
assertions. No test parses it, and none asserts anything about its permissions, its jobs, or the
absence of a push. A template copied verbatim into every generated prototype is the highest-reach
artifact this skill ships and is the one with no contract test — the "text that ships with no guard
at all" shape `CLAUDE.md` records as the weakest and easiest to miss.

After IMPL-1 the exposure **inverts**: the removed self-push is exactly the change a later author
restores "to fix the missing `.fig`", and without an assertion the restoration is invisible.

The existing `test_refresh_workflow_keeps_all_loop_guards_and_full_history` asserts `contents: write`
and the bot commit message. It is not a test to keep passing — it pins the defect. This card
replaces it.

#### What to do

1. **Add `pyyaml` to `[project.optional-dependencies] dev` in `pyproject.toml`.** Test-only. Do not
   touch `project.dependencies`, README, `install.sh` or `finding_guard.py`'s ImportError message.
   The reasoning and the declined alternative are in this guide's triage section; put a short
   version in the new module's docstring so the next reader does not re-litigate it.
2. **Write `tests/test_prototype_refresh_workflow_contract.py`** with class
   `PrototypeRefreshWorkflowContractTests` and these exact method names, because IMPL-1's and this
   card's probes name them:
   - `test_the_template_is_parseable_yaml_with_one_trigger_and_named_jobs`
   - `test_no_job_grants_write_access_to_repository_contents`
   - `test_no_step_in_any_job_runs_git_commit_or_git_push`
   - `test_the_publish_job_uses_the_official_pages_actions_and_environment`
   - `test_the_published_package_excludes_git_and_build_dependencies`
   - `test_the_generated_fig_reaches_the_published_package`
3. **Derive each assertion from the invariant, not from the file that happens to be correct.**
   Walk every job, every step, every `run:` and `uses:` — never a fixed step index and never a list
   of the steps that exist today. The permission check reads the effective mapping, so `write` in
   any spelling, at workflow or job level, fails. The package check walks the include entries the
   assembly step names and fails on any entry whose first path segment is `.git`, `tools`,
   `node_modules` or `research`.
4. **Replace the stale assertion in `tests/test_design_prototype_stakeholder_loop.py`.** Rename
   `test_refresh_workflow_keeps_all_loop_guards_and_full_history` to
   `test_refresh_workflow_publishes_once_from_one_process_and_keeps_full_history` and rewrite its
   body: `fetch-depth: 0` still present; `contents: write`, `[skip ci]`, `paths-ignore` and the bot
   commit message all **absent**; PHASE 9 carrying `The workflow publishes; it never pushes.` and no
   longer carrying "Keep its three loop guards intact"; the "two valid changelog orders" passage
   still present.
5. **Assert that documentation and template describe the same architecture** — the operator's DoD
   clause that nothing else covers. The honest form is a small set of paired facts read from both
   artifacts: the template deploys with Pages actions **and** PHASE 9 says Source: GitHub Actions;
   the template writes nothing back **and** PHASE 9 says so; the template packages the `.fig`
   **and** PHASE 9 states where the `.fig` is.

Follow the pattern in: `tests/test_npm_audit_workflow_contract.py` for keeping literal strings
literal where the string *is* the contract, and `tests/test_dependency_contract.py` for the
derive-then-assert-both-directions discipline.

#### Scope

- Files: `tests/test_design_prototype_stakeholder_loop.py`, `pyproject.toml`
- New files: `tests/test_prototype_refresh_workflow_contract.py`
- Dependencies: `pyyaml` (dev extra only)

#### Definition of Done

- [ ] **DoD 1 — the YAML is parsed.** The new module loads the template with `yaml.safe_load` and
      the parse failing is itself a test failure with the template path named.
- [ ] **DoD 2 — no write permission survives anywhere.** The permission assertion reads the merged
      workflow-level and job-level mappings and fails on `contents: write` however it is spelled.
- [ ] **DoD 3 — the self-push is blocked.** `test_no_step_in_any_job_runs_git_commit_or_git_push`
      walks every step of every job and fails on `git commit` or `git push` in any `run:` block,
      including multi-line and heredoc forms. Its revert probe below is what proves it can fail.
- [ ] **DoD 4 — the Pages contract is asserted:** `upload-pages-artifact` and `deploy-pages` are
      both used, the deploying job declares `environment` named `github-pages`, and the workflow's
      permissions include `pages: write` and `id-token: write`.
- [ ] **DoD 5 — the package contents are asserted:** no include entry reaches `.git`, `tools`,
      `node_modules` or `research`, and the generated `.fig`, `changelog.json` and the use-case
      outputs are all named.
- [ ] **DoD 6 — template and documentation agree**, per step 5 above, in at least three paired
      facts.
- [ ] The old `test_refresh_workflow_keeps_all_loop_guards_and_full_history` no longer exists under
      that name and no assertion of its body survives that IMPL-1 made false.
- [ ] `tests/test_dependency_contract.py::DeclaredDependencyTests::test_the_runtime_dependency_list_is_the_single_one_this_story_covers`
      is green **and unedited** — `git diff --stat tests/test_dependency_contract.py` is empty.
- [ ] Full repository suite green, with the new module included, and `ruff format --check` /
      `ruff check` clean on it.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `design-prototype/templates/prototype-refresh.yml`
- **payload_old:**
  ```
        run: node tools/refresh.js
  ```
- **payload_new:**
  ```
        run: |
          node tools/refresh.js
          git push
  ```
- **command:** `python3 -m unittest tests.test_prototype_refresh_workflow_contract`
- **predicted reddened set:** `PrototypeRefreshWorkflowContractTests::test_no_step_in_any_job_runs_git_commit_or_git_push`
- **note:** this is the operator's "a test that blocks reintroducing the self-push", measured rather
  than asserted. The payload's leading indent is the eight spaces a step key carries under
  `      - name:`; IMPL-1's DoD keeps `run: node tools/refresh.js` as a single unique line so the
  payload cannot be ambiguous. Restore is checked byte-for-byte, and the command is scoped to the
  new module so no unrelated red enters the difference. If IMPL-1 shipped the generator step with a
  different `run:` spelling, **re-specify the payload against the shipped file before running** —
  a payload not present verbatim is refused as `payload-absent`, and inventing a matching string is
  how a vacuous probe ships.

#### Edge cases

- **A skipped test is not a guard.** If `pyyaml` is missing the module must fail, not skip.
  `CLAUDE.md` records a guard that fired on only one platform as a measured defect shape; an
  import-guarded skip is the same shape.
- **`ruff` and `mypy`.** `mypy` reads only `tools` and `references/finding_guard.py`, so the new test
  is outside it; `ruff` sweeps it and must pass.
- **The include list may be expressed several ways** (an `rsync --files-from`, a `cp` loop, an
  explicit `path:` list). Assert the *effect* — which paths the package can contain — rather than
  the shell idiom, or the test pins IMPL-1's implementation choice instead of the operator's rule.
- **Do not assert the action version majors.** They will be bumped; the contract is which actions,
  which environment, which permissions.

#### Test scenarios

- **Unit:** each assertion fails on a hand-mutated copy of the template held in the test's own
  temporary directory — the cheapest way to prove the sweep is not vacuous before the integrator's
  probe confirms it.
- **Integration:** the full suite green with both the rewritten stakeholder-loop assertion and the
  new module.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2 (it asserts over both artifacts)
- Blocks: IMPL-4

---

### IMPL-4: The version bump says what was repaired

**Source:** `docs/audits/operator-findings-20260806-2119.md#OP-01`, `docs/audits/operator-findings-20260806-2119.md#OP-05`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — the toolkit's own record (**orchestrator only**)
**Reasoning tier:** standard
**Requires:** the orchestrator's own hands — `version.txt`, `CHANGELOG.md` and `CLAUDE.md` are
shared files no parallel agent may write (`references/runtime-execution.md` Step 3)

#### Context

The operator's instruction is explicit and is the last clause of their Definition of Done: bump the
version and describe the change as **the repair of a defective publishing architecture, not a local
exception**. The reason it matters is `OP-05`: `templates/prototype-refresh.yml` ships
byte-for-byte, so every prototype generated before this round carries the old one, and the version
is the only thing that tells an operator which side of the repair their copy came from.

This card is written for the orchestrator in the sequential round because its three files are the
shared ones. **A verifier finding IMPL-1, IMPL-2 or IMPL-3 not landed must record this card
`blocked`, not `verified`** — it describes their result, so it cannot be true before they are.

#### What to do

1. Bump `version.txt` from `6.1.0` to `6.2.0`. Minor, not patch: a shipped template's architecture
   changed and a new on-demand reference exists. Not major: nothing in the toolkit's own interface
   breaks.
2. Add the `CHANGELOG.md` entry. Lead with the architecture: the refresh template published by
   writing to the branch Pages served, so one push published twice; it now regenerates, packages and
   deploys in one process with `contents: read`. Name the `.fig` route, name the package boundary,
   and point at the migration reference for prototypes already carrying the old template. Do not
   write it as a bug fix in one repository.
3. Update `CLAUDE.md`'s `- Version:` line under Current state to match.

#### Scope

- Files: `version.txt`, `CHANGELOG.md`, `CLAUDE.md`
- New files: none

#### Definition of Done

- [ ] `version.txt`, `CHANGELOG.md`'s newest heading and `CLAUDE.md`'s Current-state line all read
      `6.2.0`, and `tests/test_version_consistency.py` is green.
- [ ] `AGENTS.md` carries no literal semver (`test_agents_md_names_no_literal_toolkit_semver`).
- [ ] The changelog entry names the architecture repair, the permission reduction, the `.fig` route
      and the migration reference — four facts, not one line.
- [ ] IMPL-1, IMPL-2 and IMPL-3 are all landed and the full suite is green before this card is
      started; otherwise the card is `blocked`.
- [ ] Revert probe specified below, byte-exactly.

#### Revert probe

- **target:** `version.txt`
- **payload_old:**
  ```
  6.2.0
  ```
- **payload_new:**
  ```
  6.1.0
  ```
- **command:** `python3 -m unittest tests.test_version_consistency`
- **predicted reddened set:** `VersionConsistencyTests::test_version_copies_agree_on_the_live_tree`
- **note:** the file's whole content is the version plus a newline, so the payload is unique by
  construction. Scoped to one module: `version.txt` sits on no skill's invocation path, so no budget
  test is expected in the difference.

#### Edge cases

- The gate block is byte-identical across `CLAUDE.md`, `AGENTS.md`, `README.md` and
  `.github/workflows/tests.yml`. This card changes no gate command; if it ever needs to, all four
  move together.
- `CLAUDE.md`'s Current-state and Gotchas sections carry claims this round makes stale — the
  three-loop-guards story is not recorded there, but check before committing.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3
- Blocks: nothing

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round, cheapest first — then split by file ownership
inside each round. Each agent below owns exactly the files listed for it; **no path is owned by two
agents in the same round**, and no agent line carries a tier range.

**The cheapest-first ordering is inverted here, deliberately.** Round 1 is `high` and Round 2 is
`standard`, because IMPL-3 asserts over the artifacts IMPL-1 and IMPL-2 produce and a blocker must
never sit in a later round than the card it blocks. Dependency wins over cost ordering; every round
is still single-tier, so no line about a knowingly-kept mixed bundle is owed.

**The launch call is itself a tier lever and is checked before Round 1 rather than assumed.** This
plan spans **two** tiers, so per `references/runtime-execution.md` Step 2, a session without an
explicit user opt-in to multi-agent orchestration must **stop and ask** for it, naming that every
Round 2 and Round 3 card resolves its effort off-table without it. The opt-in is per turn and is
never carried over from a previous round.

**Launch precondition.** At planning time a sibling round held `start-impl/SKILL.md`,
`tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_runtime_execution_contract.py`
uncommitted. Confirm that round is integrated and `git status` is clean for
`tests/fixtures/skill-behaviour/context-budget.json` before launching Agent 2, or two rounds write
one fixture.

**Round 1 is knowingly red at its boundary.**
`tests/test_design_prototype_stakeholder_loop.py::test_refresh_workflow_keeps_all_loop_guards_and_full_history`
asserts `contents: write` and the bot commit message, and IMPL-1 makes both false. Neither Round 1
agent may edit that file — it belongs to IMPL-3 in Round 2. Every Round 1 agent brief states this,
so the failure is a planned boundary rather than a defect an agent tries to "fix" outside its scope.

**Probes are specified in Round 1 and 2, executed in Round 3.** Two of the four target files another
card owns, and IMPL-1's probe names a test module that does not exist until Round 2. No agent runs a
probe in the shared tree.

### Round 1 — `high` (parallel)

- **Agent 1 — Workstream A: the shipped workflow** — IMPL-1 — files: `design-prototype/templates/prototype-refresh.yml` — complexity: M — reasoning: high
- **Agent 2 — Workstream B: the skill's own text** — IMPL-2 — files: `design-prototype/SKILL.md`, `references/design-prototype-publishing.md` (new), `tools/skill_payload_budget.py`, `tests/fixtures/skill-behaviour/context-budget.json` — complexity: M — reasoning: high

### Round 2 — `standard` (after Round 1)

- **Agent 3 — Workstream C: the guard** — IMPL-3 — requires: Workstream A and Workstream B — files: `tests/test_prototype_refresh_workflow_contract.py` (new), `tests/test_design_prototype_stakeholder_loop.py`, `pyproject.toml` — complexity: M — reasoning: standard

### Round 3 (sequential) — Integration, IMPL-4, and the probes

- **IMPL-4** — the orchestrator's own card — files: `version.txt`, `CHANGELOG.md`, `CLAUDE.md` — complexity: S — reasoning: standard
- Execute all four specified probes, serialised, in an isolated `git clone --local` at the round's
  commit — never a worktree, whose `core.symlinks=false` checkout breaks every `{skill}/references`
  link here. Record the reddened **set difference** against each command's own baseline, never a raw
  total. `tools/probe_runner.py` validates all four (every predicted name resolves under `tests/`),
  and it refuses a `payload-absent` or inert payload before measuring — if IMPL-1 shipped a
  different `run:` spelling, re-specify IMPL-3's payload against the shipped file rather than
  forcing it through.
- Re-run `python3 tools/skill_payload_budget.py` and
  `test_the_recorded_family_maximum_matches_a_live_remeasure` after both Round 1 agents land. IMPL-2
  owns both records, but `design-prototype/SKILL.md` is the `design` family maximum and the
  reconciliation is a gate-time fact — name the cause in the implementation report if the figure
  moved from what IMPL-2 recorded.
- Run the full gate block from `CLAUDE.md`, both the Python suite and
  `design-prototype/tools`' Node suite, **with the round's new artifacts staged** (`git add`).
  `NamedModelInReportsTests` reads `git ls-files`, so an unstaged implementation report is invisible
  to the content-level gate meant to check it.
- `python3 references/finding_guard.py check --root . --base HEAD` last, with everything staged.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1     | 2 | 2 | M | high | none |
| 2     | 1 | 1 | M | standard | Round 1 |
| 3     | 1 sequential | IMPL-4 + integration | M | standard | Round 2 |

### File ownership, checked pairwise across every round

| File | IMPL-1 | IMPL-2 | IMPL-3 | IMPL-4 |
|---|---|---|---|---|
| `design-prototype/templates/prototype-refresh.yml` | owns | — | reads | — |
| `design-prototype/SKILL.md` | — | owns | reads | — |
| `references/design-prototype-publishing.md` | — | owns (new) | — | — |
| `tools/skill_payload_budget.py` | — | owns | — | — |
| `tests/fixtures/skill-behaviour/context-budget.json` | — | owns | — | — |
| `tests/test_prototype_refresh_workflow_contract.py` | — | — | owns (new) | — |
| `tests/test_design_prototype_stakeholder_loop.py` | — | — | owns | — |
| `pyproject.toml` | — | — | owns | — |
| `version.txt`, `CHANGELOG.md`, `CLAUDE.md` | — | — | — | owns |

No path appears twice in any column pair that shares a round. IMPL-3 *reads* two files it does not
own; reading is not ownership and IMPL-3 runs after both.

## Handoff
- Source: `docs/audits/operator-findings-20260806-2119.md`
- Scope: `docs/audits/operator-findings-20260806-2119.md#{OP-01,OP-02,OP-03,OP-04,OP-05}`
- State: `planned`
- Evidence: `2dccb09` — `python3 references/finding_guard.py open --root .` lists all five refs as open (206 open in total); guide written against that commit and checked with `finding_guard.py check --root . --base HEAD` staged; working tree carried an unrelated sibling round on `start-impl/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_runtime_execution_contract.py`
- Next: `/start-impl docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158.md` in a **new session**, after confirming the sibling round is integrated
