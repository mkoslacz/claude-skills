# Implementation Guide — Code Review v15 (mediums only)

**Toolkit version:** 11.0.0
**Source:** `docs/audits/code-review-report-v15.md`
**Generated:** 2026-08-25 22:51:14
**Severity filter:** medium
**Start profile:** default

## Scope of this guide

Four cards, one per ⚠️ medium finding in the source report: `CR-02`, `CR-03`, `CR-04`, `CR-05`.

**The operator scoped this run to "only mediums", so `CR-01` (❌ critical) is deliberately not
carded and stays open.** That is not the `medium` filter's own behaviour — the filter admits
critical too — it is an explicit operator exclusion, recorded here so a later reader does not read
the metadata row as the whole story. `CR-01` is also not agent-executable: it needs
`gh auth refresh -h github.com -s user` from the repository owner before its cause can even be
confirmed. The five 💡 low findings (`CR-06`..`CR-10`) are below the filter and remain open in the
source report, untriaged and unproposed, exactly as the filter intends.

## Triage notes

Every finding admitted by the operator's scoping became a card. No rejection and no `landed` row is
proposed, so no `docs/audits/operator-decisions-*.md` report accompanies this guide.

**Prior-cycle count per subject (Step 1.7).** No subject reaches an operator gate; the counts and
the lines behind them are recorded here so the next round does not have to re-derive them.

| Card | Subject | Prior cycles | What the search found |
|---|---|---|---|
| IMPL-1 | server-side validation of Firestore **message** documents | 0 | `design-prototype/templates/comments.rules` has three commits (`9256703` stakeholder layer, `1736ec0` comment controls, `d249763` deployable domains + panel ownership). Each changed anchors, domain admission, owner deletion or panel ownership. None named message field bounds. The nearest prior finding, `docs/audits/code-review-report-v6.md#4`, is unbounded *read* fan-out — a performance subject in `comments.js`, not a rules-level write boundary. |
| IMPL-2 | the published gate block omitting its own Node-22 precondition | 0 | Node-22 appears in several prior reports, but as different subjects: `operator-findings-20260817-1717-node-gate-unbounded-wait.md` (an unbounded wait) and `operator-findings-20260819-1230-session-waste.md#OP-11` (the **agent-launch brief** carrying no execution-environment facts). `OP-11` is the closest and is **closed** — `finding_guard.py open` returns no `session-waste` row. Its artifact was `start-impl`'s brief; this card's artifact is the documented gate block. |
| IMPL-3 | `docs/tech-debt.md` stale against the deleted `lineage/` package | 0 | The staleness could not exist before `f1f4cad` (2026-08-02) deleted the package; `docs/tech-debt.md` was last touched at `b6d1903` (2026-07-31), one commit series earlier, and was missed by the deletion. The three prior reports mentioning the file all predate 2026-08-02. |
| IMPL-4 | verifying the running dev toolchain matches its declared pins | 0 (1 adjacent) | `docs/audits/code-review-v5-art_code_review_v5_20260728.md` asked for `[project.optional-dependencies].dev` to carry per-tool bounds with a written reason. That landed — the pins exist and are exact. This card's subject is the downstream one that cycle did not address: nothing checks that the toolchain actually running the gate *is* the pinned one. |

**One source expected-effect row is inadmissible, and that is a defect of the finding rather than of
the work.** `CR-05`'s observable counts declared `dev` pins whose **installed** version differs. It
reads host state through `importlib.metadata`, so no repository change can move it: adding the test
this card asks for leaves it reading `2` until somebody runs `pip install`. Per
`references/review-lifecycle.md` the row is recorded verbatim below and left alone; `outcome-review`
measures it without closing or mutating anything. IMPL-4's Definition of Done therefore carries the
repository-side criterion the observable cannot express.

`CR-02`'s observable is weaker than inadmissible but worth naming: it greps one spelling
(`boundedString(request.resource.data.body`) rather than the behaviour, so an equivalent guard
written another way would read `0` after a correct fix. IMPL-1's DoD puts the real check on the
emulator test, and the card asks the implementer to use the recommended spelling so the recorded
observable stays meaningful.

---

### IMPL-1: Bound and allowlist Firestore message documents

**Source:** `docs/audits/code-review-report-v15.md#CR-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — prototype comment security boundary
**Wave:** 1
**Reasoning tier:** high
**Requires:** Firebase emulator — `npm ci` in `design-prototype/tools`, and a JRE for the Firestore emulator (CI installs temurin 21 for this job)

#### Context
`design-prototype/templates/comments.rules` validates thread documents meticulously: `validAnchor`
checks the anchor's exact key set both ways and runs every string through `boundedString`, down to
`boundedString(anchor.text, 0, 4000)`. The `match /messages/{messageId}` block a few lines below does
none of that. Its `allow create` checks parent status, author uid/email and `agent == false`; its
`allow update` checks authorship and that `agent` is preserved. Neither constrains the key set or any
value.

Firestore rules are the only server-side boundary here — the browser client is not one, because a
reviewer holding a valid token can write straight to the REST API. So today an authenticated reviewer
can attach arbitrary extra fields to a message, push `body` up to Firestore's per-document limit, and
choose their own `createdAt`. That last one is not merely cosmetic: `messageData` reads it and
`compareByTimestampThenId` (`design-prototype/templates/proto-comments.js`) sorts on it, so a chosen
value reorders a thread for every reviewer.

#### Reading at guide time
Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** message-body bound clauses in the rules template
- **Read how:** `grep -c 'boundedString(request.resource.data.body' design-prototype/templates/comments.rules`
- **Value at emission:** 0

#### What to do
1. In the `match /messages/{messageId}` block of `design-prototype/templates/comments.rules`, give
   `create` the same shape `validAnchor` already models: assert the exact key set with `hasOnly`
   **and** `hasAll`, and put `body` through the existing `boundedString` helper. Use the spelling the
   finding recommends — `boundedString(request.resource.data.body, 1, 4000)` — so the recorded
   observable above actually measures this change.
2. Constrain `update` so an author editing their own message cannot grow the document: add a
   `.diff(resource.data).affectedKeys().hasOnly([...])` clause the way the thread `update` rules
   directly above already do.
3. Close the forgeable `createdAt`. **Read the writers before choosing how.**
   `proto-comments.js`'s `create` and `reply` currently write `new Date().toISOString()` — a *string*,
   not a Firestore timestamp — so a bare `request.resource.data.createdAt == request.time` would
   reject every legitimate client write. Two honest routes: bound the string's shape and length in
   the rule and accept that the value stays client-chosen, or migrate the writers (browser **and**
   any Admin-SDK writer) to a server timestamp and then assert `request.time`. Pick one, and say in
   the implementation report which and why. Whichever you pick, the DoD below is what you are
   measured against.
4. Extend the emulator suite with the refusal cases. `design-prototype/tools/test/comments/owner-rules.emulator.js`
   and its siblings are the pattern; `npm run test:comments-owner` is the runner.

Follow the pattern in: `validAnchor` and the thread `allow update` block in the same file — this card
is applying an existing local convention to the one collection that never got it.

#### Scope
- Files: `design-prototype/templates/comments.rules`, `design-prototype/tools/test/comments/`
- Possibly: `design-prototype/templates/proto-comments.js` and any Admin-SDK message writer, **only**
  if route (b) of step 3 is chosen
- New files: none expected
- Dependencies: none

#### Definition of Done
- [ ] A message `create` carrying a key outside the message schema is refused by the rules
- [ ] A message `create` whose `body` exceeds the bound is refused; a normal-length one still succeeds
- [ ] A message `create` with an empty `body` is refused
- [ ] A message `update` that adds a key beyond the permitted edit set is refused
- [ ] A reviewer cannot write a `createdAt` that places their message ahead of an existing one — by
      whichever of step 3's two routes was chosen, stated in the report
- [ ] Every refusal above is covered by an emulator test that fails if the rule is reverted
- [ ] `npm run test:comments-owner`, `npm run test:comments-anchor` and `npm run test` pass in
      `design-prototype/tools`
- [ ] The Python gate block passes too — `design-prototype/**` is read by Python contract suites

#### Edge cases
- A message whose `body` is exactly at the bound is accepted, and one byte over is refused.
- A `body` of whitespace only is refused, because `boundedString` with a non-zero minimum already
  requires a non-space character and messages should not be weaker than anchors.
- An agent-authored message written through the Admin SDK still lands, because the Admin SDK bypasses
  rules — the new clauses must not be asserted in a way that a test only exercises through the
  bypassing path and therefore never actually checks.
- A thread whose status is `deleting` still refuses message creation, unchanged by this card.

#### Test scenarios
- **Unit (emulator):** a `create` with `{createdAt, author, body, agent, extra: 1}` is refused, while
  the same payload without `extra` succeeds — the assertion fails if `hasOnly` is dropped.
- **Unit (emulator):** a `create` whose `body` is one character over the bound is refused and a
  one-character `body` succeeds — fails if the `boundedString` call is removed.
- **Integration (emulator):** an authenticated non-owner reviewer performing the full create → reply →
  resolve path still succeeds end to end, so the new clauses did not lock out the ordinary flow.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: State the Node-22 precondition inside the published gate block

**Source:** `docs/audits/code-review-report-v15.md#CR-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — documentation contract
**Wave:** 1
**Reasoning tier:** standard

#### Context
The gate block's first command is `python3 tools/concurrent_test_run.py`, and that command needs Node
22 on `PATH`: `tests/node_runtime.py`'s `resolve_node_22` **fails** — not skips — on any other major,
because a silent skip once let a suite with fewer collected tests still print `OK`. The block's only
Node-22 notes sit roughly 27 lines further down, beside the npm commands. An operator running the
block top to bottom on a different Node therefore gets two red modules and no explanation from the
thing they are reading.

`CLAUDE.md`'s Gotchas do carry the rule, hundreds of lines below. The block is what gets copy-pasted,
and it is the artifact this card fixes.

**Tier note.** The gate block exists in four places, which would ordinarily read as ">3 files → high".
It is not four modules of reasoning: `test_every_documented_gate_block_copy_is_identical` pins three
Markdown copies byte-identically, so this is one edit replicated mechanically, and
`test_ci_runs_the_coverage_commands_the_docs_publish` compares CI's *commands* by containment rather
than comparing the block, so the workflow needs no matching edit. Three files, one edit — `standard`.

#### Reading at guide time
Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** Node mentions inside the gate block above its first command
- **Read how:** `sed -n '/^## Quality gates/,/^python3 tools\/concurrent_test_run.py$/p' CLAUDE.md | grep -ci 'node'`
- **Value at emission:** 0

#### What to do
1. Add one comment line immediately above `python3 tools/concurrent_test_run.py` inside the gate
   block, saying that Node 22 must be on `PATH` and that the suite refuses any other major. Match the
   voice of the comment already sitting above that line.
2. Make the identical edit in all three Markdown copies — `CLAUDE.md`, `AGENTS.md`, `README.md`. They
   must stay byte-identical.
3. Confirm `.github/workflows/tests.yml` needs no change: it already selects Node 22 via
   `actions/setup-node@v4` before the Python job, and the CI-tie test matches commands by containment.
   If that turns out to be wrong, fix it rather than weakening the test.

#### Scope
- Files: `CLAUDE.md`, `AGENTS.md`, `README.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The gate block names its Node-22 precondition above its first command, in all three copies
- [ ] `tests.test_version_consistency` passes, including the byte-identity and CI-tie assertions
- [ ] `python3 tools/skill_payload_budget.py` still exits 0
- [ ] The added text is a comment inside the fenced block, so pasting the block still runs

#### Edge cases
- Changing only one or two of the three copies reddens `test_every_documented_gate_block_copy_is_identical`,
  so a partial edit fails rather than shipping a divergent block.
- The added line is a `#` comment, so a reader who pastes the whole block into a shell executes the
  same commands as before and gets no new error.
- The line sits inside the `sed` range the recorded observable uses — above
  `python3 tools/concurrent_test_run.py` and below `## Quality gates` — so a correct fix moves that
  reading off `0`. Placing it after the first command would satisfy a careless reading of this card
  and leave the observable at `0`.

#### Test scenarios
- **Unit:** `test_every_documented_gate_block_copy_is_identical` fails when the line is added to
  `CLAUDE.md` alone, and passes once all three carry it — that is the revert probe for this card.
- **Integration:** `test_ci_runs_the_coverage_commands_the_docs_publish` still passes, proving the
  added comment did not break the workflow-to-docs command tie.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: Repair `docs/tech-debt.md` against the deleted `lineage` package

**Source:** `docs/audits/code-review-report-v15.md#CR-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — documentation contract
**Wave:** 1
**Reasoning tier:** standard

#### Context
`docs/tech-debt.md` is the overflow backlog `session-wrap-up/SKILL.md` routes low-impact items into.
Its line 8 tells the reader to run `python3 references/lineage-v4.py project-cases --root .`; that
file does not exist. Its `## lineage/ internals` section documents debt in `lineage/projection_handlers.py`,
`lineage/cli.py` and `lineage/ingress.py`, but `git ls-files lineage/` returns nothing — the package
was deleted at `f1f4cad` (2026-08-02) and only a stale `__pycache__` remains on disk. Its `## Skills`
section describes a `start-impl` incident template with fields "Reported changes" and "Time wasted";
none of those strings occurs in `start-impl/SKILL.md`.

`docs/pipeline-notes.md` was correctly updated when the graph was removed. This file was missed in the
same change, and every session routed here since has been appending to a document whose executable
instruction fails.

#### Reading at guide time
Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** references to the deleted `lineage` package in the backlog doc
- **Read how:** `grep -c 'lineage' docs/tech-debt.md`
- **Value at emission:** 9

#### What to do
1. Replace the line-8 read instruction with the command that actually reads open work today:
   `python3 references/finding_guard.py open --root .`.
2. Remove the `## lineage/ internals` section outright. Its four bullets describe files that do not
   exist; there is nothing to migrate.
3. Go through `## Skills` bullet by bullet and keep only what is still true against the tree. Check
   each claim rather than assuming — the `start-impl` incident-template bullet and the "Lineage graph
   evidence" clause in the goal-mode bullet are both known stale, and the `session-wrap-up` symlink-cache
   bullet may still hold.
4. Once the file is repaired, remove the Gotchas line in `CLAUDE.md` that records this staleness — it
   cites `docs/audits/code-review-report-v15.md#CR-04` and exists only until this card lands. Leave the
   rest of that Gotchas list alone.

#### Scope
- Files: `docs/tech-debt.md`, `CLAUDE.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `docs/tech-debt.md` names no file that does not exist in the tree
- [ ] Its read instruction runs and exits 0 as written
- [ ] Every retained bullet was checked against the tree, and the report says which were dropped
- [ ] The `CLAUDE.md` Gotchas line about this staleness is gone
- [ ] `tests.test_version_consistency` and `tests.test_skill_behaviour` pass — both read `CLAUDE.md`

#### Edge cases
- The file ends up empty of real items rather than partly stale; an empty backlog with its heading and
  read instruction intact is a correct outcome here, not a reason to keep dead bullets as filler.
- `session-wrap-up/SKILL.md` still routes overflow items to this path, so the file must continue to
  exist and keep its heading — deleting it would break that instruction.
- Removing the `CLAUDE.md` Gotchas line changes that file's bytes; `CLAUDE.md` is on no mandatory skill
  invocation path, so no context-budget family moves, but the modules that read it must still pass.

#### Test scenarios
- **Unit:** `grep -c 'lineage' docs/tech-debt.md` returns 0, and every path the file still names
  resolves — a claim that fails the moment a dead reference is left behind.
- **Integration:** the full Python gate passes with both `docs/tech-debt.md` and `CLAUDE.md` edited,
  proving the `CLAUDE.md` removal did not disturb a suite that reads it.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Assert the running dev toolchain is the pinned one

**Source:** `docs/audits/code-review-report-v15.md#CR-05`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — dependency contract
**Wave:** 1
**Reasoning tier:** standard

#### Context
`pyproject.toml` pins the dev toolchain exactly — `ruff==0.16.0`, `mypy==2.3.0`, `coverage==7.15.2`,
`pyyaml==6.0.3` — and CI installs precisely those through `pip install -e ".[dev]"`. Nothing checks
that a local run is using them. It currently is not: the environment that produced the source report
resolves ruff 0.16.2 and coverage 7.15.4, with no virtualenv active. Formatter output and lint rule
sets both move inside a ruff patch range, so "green locally" and "green in CI" are not the same
measurement — and with CI red, local is the only gate anyone runs.

`tests/test_dependency_contract.py` already makes exactly this argument for the runtime dependency,
in its own words: a pin bounds a range, and a test is the early warning a range cannot give. The dev
half never got the same treatment.

#### Reading at guide time
Copied verbatim from the source finding's `## Expected effects` row:

- **Observable:** declared `dev` pins whose installed version differs
- **Read how:** `python3 -c "import tomllib,importlib.metadata as m;d=tomllib.load(open('pyproject.toml','rb'))['project']['optional-dependencies']['dev'];print(sum(1 for s in d for n,v in [s.split('==')] if m.version(n)!=v))"`
- **Value at emission:** 2

**This row is inadmissible and the card does not chase it.** It reads installed-package metadata, so
only `pip install` moves it — the work below will leave it at `2` on this host and that is not a
failure of the work. The DoD carries the repository-side criterion instead. Recorded, not repaired:
`outcome-review` owns measuring it, and nothing here closes or mutates it.

#### What to do
1. Add a test to `tests/test_dependency_contract.py` that reads `[project.optional-dependencies].dev`
   from `pyproject.toml`, splits each `name==version`, and asserts `importlib.metadata.version(name)`
   equals the pin.
2. Derive the subject set from the manifest — do not list the four tools. The module's own docstring
   explains why at length: a literal list keeps passing after the artifact changes underneath it.
   Assert the derived set is non-empty before comparing, the way `PrivateSurfaceTests` already does.
3. Skip cleanly, naming the package, when a pinned tool is not installed at all — that is the
   legitimate case of someone running a subset without the dev extra, and it is a different condition
   from a version mismatch. Give each branch its own greppable message, following `resolve_node_22`
   in `tests/node_runtime.py`.
4. Do not change the pins and do not add a tool. Making this host green is an operator action
   (`python3 -m pip install -e ".[dev]"`), not part of this card.

Follow the pattern in: `tests/test_dependency_contract.py` — `test_the_installed_version_satisfies_the_declared_range`
is the nearest existing shape.

#### Scope
- Files: `tests/test_dependency_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test derives every `dev` pin from `pyproject.toml` and compares it to the installed version
- [ ] The subject set is derived, asserted non-empty, and no tool name is hardcoded in the assertion
- [ ] A missing package skips with a message naming it; a mismatched version fails with a message
      naming the package, the pin and what is installed
- [ ] The test is proven non-inert: a revert probe changing one pin in a temporary copy of the
      manifest reddens exactly this test, and the reddened set is recorded
- [ ] `python3 -m coverage report --include='tools/*' --fail-under=83` still passes
- [ ] The test's own module runs green under a correctly installed environment

#### Edge cases
- On this host the new test **fails** until someone installs the pinned versions; that failing run is
  the test working, and the implementation report must say so rather than weakening the assertion to
  make the suite green.
- A pin written without `==` — a range rather than an exact pin — must not crash the split; the test
  either handles it or asserts that every `dev` entry is exact, and says which it chose.
- `pyyaml` is declared lowercase and its distribution metadata is `PyYAML`; the lookup must survive
  that, which `importlib.metadata` normalisation already handles — a test that hardcodes the casing
  would not.

#### Test scenarios
- **Unit:** with a temporary manifest whose `ruff` pin is altered, the new test fails and names ruff;
  with the real manifest and a correctly installed environment it passes.
- **Unit:** with a pin naming a package that is not installed, the test skips rather than fails, and
  the skip message contains the package name.
- **Integration:** `python3 -m unittest tests.test_dependency_contract` is green in an environment
  installed from `pip install -e ".[dev]"`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Message-document field allowlist and value bounds in Firestore Rules | IMPL-1 | `design-prototype/templates/comments.rules` | IMPL-1 |
| Declared-pin-versus-installed assertion for the dev toolchain | IMPL-4 | `tests/test_dependency_contract.py` | IMPL-4 |

Neither pattern is consumed by another card in this guide, so no card ordering follows from them.

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Workstreams are composed by file ownership and dependencies first. The active launch call carries
per-agent model and reasoning-effort selectors, so tier and start profile stay per-agent and create
**no** tier-only wave boundary — the three workstreams have disjoint owned paths and run together in
one guide execution wave. All waves sit inside this guide's initial `/start-impl` attempt; no wave
alone consumes or increments `delivery_round`. That attempt's fresh independent verify completes one
round. Each agent below owns exactly the files listed for it; no path is owned by two agents, and no
agent line carries a tier range or a mixed start profile.

Workstream A bundles IMPL-2 and IMPL-3 because both write `CLAUDE.md` — same file, same workstream.
They are otherwise independent and may be done in either order within that agent.

**Launch note.** An isolated agent worktree is cut from `origin/main`, not from local `HEAD`, and this
guide is committed locally and unpushed — so an agent will find its base stale by construction. Give
each agent the authorised recovery verbatim: a **clean** tree whose `HEAD` is an **ancestor** of the
expected base runs `git merge --ff-only <expected base>`, reports the new `HEAD`, and **proceeds**;
only a **divergent or dirty** tree stops. Tell them the mismatch is expected. A bare "STOP" is
narrower than the contract and has burned three recorded waves.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream B: prototype comment security boundary** — IMPL-1 — files: `design-prototype/templates/comments.rules`, `design-prototype/tools/test/comments/*`, conditionally `design-prototype/templates/proto-comments.js` — complexity: M — reasoning: high
- **Agent 2 — Workstream A: documentation contract** — IMPL-2, IMPL-3 — files: `CLAUDE.md`, `AGENTS.md`, `README.md`, `docs/tech-debt.md` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: dependency contract** — IMPL-4 — files: `tests/test_dependency_contract.py` — complexity: S — reasoning: standard

Every wave here is single-tier per agent, so no mixed-bundle line is owed.

### Guide execution wave 2 (sequential) — Integration
- Verify all changes together and resolve conflicts.
- **Run both language gate blocks, not one.** The Python and Node suites read each other's files: a
  card scoped to `design-prototype/` reddens Python contract tests, and a card scoped to Markdown
  reddens Node contract tests that read `design-prototype/SKILL.md`. An orchestrator gating this round
  with one language's block will commit the other language's breakage.
- Select Node 22 on `PATH` first (`/usr/local/opt/node@22/bin` on this host). The Python suite refuses
  any other major, which is the very defect IMPL-2 documents.
- Run the block as `CLAUDE.md` currently spells it, not from memory, and read each gate's own exit
  code — not a neighbouring command's, and not a variable captured through a pipe.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 3 | IMPL-1, IMPL-2, IMPL-3, IMPL-4 | M | high (Agent 1), standard (Agents 2, 3) | default | none |
| 2     | 1 sequential | integration | S | high | default | wave 1 |

## Handoff
- Source: `docs/audits/code-review-report-v15.md`
- Scope: `docs/audits/code-review-report-v15.md#CR-02`, `docs/audits/code-review-report-v15.md#CR-03`, `docs/audits/code-review-report-v15.md#CR-04`, `docs/audits/code-review-report-v15.md#CR-05`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md`
