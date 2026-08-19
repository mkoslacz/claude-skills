# Implementation Verification Report — the IMPL-01 / IMPL-04 repair

## Verification moment
- **Date:** 2026-08-19 07:00:00
- **Branch:** `main`
- **Commit:** `58264b55524362e8c908a93cdfdb8d9c5f53600e` — *docs: repair IMPL-01/IMPL-04 and land the probe-row and waiver rules*
- **Impl guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`
- **Implementation report:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0618.md`
- **Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
- **First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- **Attempted cards:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#{IMPL-01,IMPL-04}` — the repair set the 0450 head named, explicit, no duplicate, none outside the guide
- **Source reports:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202.md`, `docs/audits/code-review-report-v11.md`
- **Reviewer:** Claude (impl-verify skill), fresh independent session with no implementation reasoning
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** Claude runtime. **Model half, resolved: Opus 5** (`claude-opus-5`), the promoted rung of the `standard` pair in `references/runtime-execution.md`. **Effort half, not resolved:** this session was launched by a workflow orchestration script and the launch call's `effort` argument is not observable from inside it, so no point on the scale can be named; per `CLAUDE.md` it is recorded unresolved rather than guessed, and the two halves are resolved independently. The rung is at least Opus 5 / `standard`-promoted and never `economy`. The final implementing rung the 0618 report records is workstream A `high` → Opus 5 at `xhigh`, with IMPL-04 performed by the orchestrator; on the model half this verifier is at that rung, and on the effort half the comparison cannot be completed and is stated rather than papered over.
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 900000000`, `--min-free-bytes 2000000000`. Conservative estimate 18,415,616 allocated / 16,076,869 logical bytes; method: *"git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case (four bytes per code point plus a byte-order mark) applied to 0 paths; 0 declared checkout filters neutralized per command (none), so every filtered path — a Git LFS pointer file included — materializes as its raw blob at exactly this size; sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096"*. Observed free bytes 10,872,733,696 → 10,854,277,120; managed allocated 0 → 18,006,016; managed logical 0 → 16,113,257. Live owners before `[]`, after one — concurrency 1 against a limit of 2. `"admitted": true`, `"refusal_reason": null`; no refusal.
- **Managed-probe owner closeout:** one serial owner, `verifier:impl-verify-20260819-0645`, `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** captured before and after the probe batch and compared with `diff`. Identical on `git rev-parse HEAD` (`58264b5…`), `sha1(git config --local --list | sort)` `9b3780be…`, `sha1(git config --global --list | sort)` `3d5bc137…`, `sha1(git show-ref)` `c8ec5603…`, `.git/worktrees` (0 entries), `.git/hooks` (14 entries), `.git/objects/info/alternates` (absent), untracked bytes (0 both times — this verifier's four spec files lived under an untracked `.probe-specs/` for the run only and were removed before the report was written). **Two fields moved and neither is this verifier's:** tracked bytes 16,074,578 / 898 files → 16,114,580 / 899, and `sha1(.git/index)` `1980f357…` → `2bbab5f9…`, both explained by one foreign staged artifact — see `### A foreign staged artifact` below.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → rc 0, `"managed_path_count": 0`, `"managed_registered_count": 0`, `"allocated_bytes": 0`, `"logical_bytes": 0`, `"violations": []`, `"duplicate_owners": []`, `"private_object_stores": []`, `"registry_path_divergence": []`, `"rows": []`.

### A foreign staged artifact

`git status --porcelain` was empty when this verification started and read
`A  docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528-verify-report-20260819-0645.md`
by the time the probe batch closed out. That is the concurrent verification of the **iv2** guide —
another session's work, left staged, neither written nor committed by this verifier. It is reported
rather than tidied away because it is in the index while the gate block below runs, so `git ls-files`
sees it and every content-level gate reads it. It is left exactly where it was found.

### The tree carries two rounds, and only one is under test

`58264b5` is a three-commit cherry-pick. Only `e17eb71` (*test: derive the Node title corpus from what
the runner prints*) belongs to this report's scope. `b35377a` and `952bd61` implement
`docs/impl-guides/v11-v12-backlog-iv2-impl-guide-20260819-0528.md#IMPL-01` and `#IMPL-02` — a
different guide, verified by a different session. The 0618 report's `Result commit: 952bd61` therefore
names the tip of a range whose last two commits are another round's; the tree state is right and the
attribution is loose. Nothing in the card measurements below depends on it, but it is what made the
re-measurement of `IMPL-02` and `IMPL-03` mandatory rather than optional (see `## Verification chain`).

### Invocation-contract validation

All five checks pass, each measured rather than read:

- the implementation report is committed at `58264b55524362e8c908a93cdfdb8d9c5f53600e`; its
  `Source guide:` and `## Handoff` name the exact guide argument, and both `## Card results` refs
  (`#IMPL-01`, `#IMPL-04`) belong to it;
- guide, Goal doc, parent cycle and implementation report agree on the five-value Goal tuple — Goal
  doc, First guide, Parent cycle, floor `medium`, profile `default`, identical values in all four
  artifacts. The guide labels the fourth field `**Severity filter:**` where the other three write
  `**Severity floor:**`; the value is byte-identical and no successor migration applies;
- the attempted-card set is explicit, has no duplicate and no card outside the guide, and equals the
  phase machine's exact repair selection `IMPL-01,IMPL-04` that the 0450 head named;
- `Previous verification-chain head` is the exact 0450 report, which verifies this same guide; and
- `git merge-base --is-ancestor dcc014d 58264b5` returns 0, so the implementation-report commit is a
  strict descendant of the chain-head commit `dcc014d5…`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 5 |
| ✅ Implemented | 4 measured here + 1 carried = 5 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 20 (the four cards walked here) |
| DoD points met | 20 (100%) |
| Tests required | 4 |
| Tests existing | 4 (100%) |
| Tests passing | Python 1126 / 1126; Node 357 total / 353 pass / 0 fail / 4 skipped |
| Branch coverage (changed files) | four documented floors, all rc 0 |
| Mutation score (changed files) | N/A — not configured |
| New findings (holistic audit) | 2 |

## Completion score: 100%

`(5 × 1.0 + 0 × 0.5) / (5 − 0) × 100`, on the cumulative chain: four cards measured `verified` in this
pass and `IMPL-05` carried forward from the 0450 head, whose declared scope has not changed since.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-01` | verified | `e17eb71`. The load-bearing claim is the runner's, and it reproduces: on Node v22.22.3 a forced failure in a nested `t.test`, a two-deep `t.test`, an `it` inside `describe`, an `it` inside `suite`, a `beforeEach` that throws, and a non-awaited subtest each printed **every ancestor** with `failureType: 'subtestsFailed'` — a failing subtest never printed alone in any shape tried. The corpus re-derives exactly: 39 discovered files, 353 sites, 352 literal + 1 dynamic, and 352 + 1 template instance + 4 dynamic = **357**, byte-identical to the `# tests 357` this verifier read from its own `timeout 900 npm run test`; the derived title *set* matches the runner's printed set modulo TAP's `\#` escaping. `NAMED_MEMBER`, `_TEST_ID`, `EMPTY_SET_MARKERS`, `RAN_COUNT` and `UNESCAPED_PIPE` are byte-identical at `ea3989d`, `71898ab` and HEAD. `PROBE-V01`/`V02`/`V03` all `match`; `PROBE-V02` measures the four-test set the 0618 report records for `PROBE-A3`. Two defects **inside the anchor it landed** are recorded as `IV-01`/`IV-02` rather than as a downgrade: both are latent, and neither is a DoD bullet. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-02` | verified | Re-measured, not abstained: `952bd61` changed `tests/test_report_content_contract.py`, this card's declared scope, after the commit the 0450 head evidences. The derived subject set grew from 1 post-rule report to **3** — the round's own 0618 report and the iv2 round's — and all three pass; pre-rule 47. `python3 -m unittest tests.test_report_content_contract` → `Ran 61 tests`, `OK`. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-03` | verified | Re-measured for the same reason and by the same reading: **3** post-rule subjects, 0 missing labels, 71 pre-rule. The 0618 report under test carries all five tuple labels itself, which is the first time this guard has had a subject that is also the artifact being verified. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-04` | verified | `fff8422` for the docstring, and the 0618 report for the half that was missing. The recorded command was run **verbatim**: it returns `raw: 225 rows / 71 files / 532 occurrences` at `ea3989d` — the commit the docstring names — and at `dcc014d`, the commit the report names, reproducing the published figure exactly. Independently, the reading the docstring actually names (`_cells` against an escape-aware split) returns **225 / 71 / 532** at both commits too. `PROBE-V04` is the declared green control: the figure is prose, so only a re-derivation can falsify it, and it now can be. `python3 -m unittest tests.test_finding_guard` → `Ran 225 tests`, `OK`. |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-05` | not checked | Abstention, not a downgrade. Neither file in its declared scope — `design-prototype/tools/README.md`, `design-prototype/tools/test/quality/readme-quality-floors.test.js` — appears in `git diff --name-only 95741b8..58264b5`, so its 0450 closure stands unchanged. |

Use exactly one row per guide card. Allowed outcomes: `verified`, `partial`, `failed`,
`not checked`, `blocked`.

## Verification chain

- Report under test: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0618.md`
- Previous verification-chain head: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- New head: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md`
- Attempted set: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#{IMPL-01,IMPL-04}`
- Re-measured set: `#IMPL-01`, `#IMPL-04` (attempted) plus `#IMPL-02` and `#IMPL-03` — previously
  `verified`, and `tests/test_report_content_contract.py` is in both cards' declared scope and
  changed at `952bd61`, after `95741b8`. The brief for this pass proposed `not checked` for every
  non-attempted card; the rule is scope change, not attempt, and the measurement says these two
  changed. They are walked rather than abstained.
- Cumulative verified set: `#IMPL-01`, `#IMPL-02`, `#IMPL-03`, `#IMPL-04`, `#IMPL-05`

---

## Probe results

Four probes, all executed by this verifier through the sole generic CLI at the exact 40-character
commit, one serial owner. `<CLI>` below abbreviates
`python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 58264b55524362e8c908a93cdfdb8d9c5f53600e --owner verifier:impl-verify-20260819-0645 --max-live-owners 2 --max-managed-bytes 900000000 --min-free-bytes 2000000000 --json`,
with the row's own `--spec` appended; every `Reddened` cell is that runner's own measured set
difference, never a prediction. The batch ran against an index carrying only the foreign staged
artifact named above; no artifact of this round was staged when they were measured.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V01` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — the Node branch of `rows_recording_a_count` | the whole `if (command is not None and command &lt; len(row) and NODE_TEST_COMMAND.search(row[command]) and node_title_members(residue)): continue` block → deleted | `<CLI> --spec .probe-specs/iv-v01.json` | match | `test_a_node_test_row_may_name_its_reddened_titles`, `test_the_node_vocabulary_reaches_only_a_node_test_row` (ran=73/73, baseline measured) |
| `PROBE-V02` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — `NODE_TITLE_MIN_WORDS` | `NODE_TITLE_MIN_WORDS = 5` → `NODE_TITLE_MIN_WORDS = 50` | `<CLI> --spec .probe-specs/iv-v02.json` | match | `test_a_node_test_row_may_name_its_reddened_titles`, `test_a_one_word_title_is_refused_and_prints_under_an_admitted_root`, `test_every_reddened_set_the_node_runner_can_print_has_a_legal_cell`, `test_the_node_vocabulary_reaches_only_a_node_test_row` (ran=73/73, baseline measured) |
| `PROBE-V03` | `…-impl-guide-20260819-0314.md#IMPL-01` | `tests/test_runtime_execution_contract.py` — the run-time-title branch of `node_title_sites` | `elif NODE_TITLE_IDENTIFIER.match(argument): sites.append(NodeTitleSite(path, line, receiver, None))` → deleted | `<CLI> --spec .probe-specs/iv-v03.json` | match | `test_every_reddened_set_the_node_runner_can_print_has_a_legal_cell` (ran=73/73, baseline measured) |
| `PROBE-V04` | `…-impl-guide-20260819-0314.md#IMPL-04` | `tests/test_finding_guard.py` — the docstring figure of `test_a_backslash_does_not_escape_a_pipe_in_a_lifecycle_row` | `escape changes what 225 rows in` → `escape changes what 999 rows in` | `<CLI> --spec .probe-specs/iv-v04.json` | green-control, ran=225/225, baseline measured | — |

`PROBE-V02` is the row that settles the 0450 head's `IV-01`: measured under the mandated CLI the set
is **four**, exactly what the 0618 report records for its own `PROBE-A3` and two more than the
superseded 0402 report claimed. `PROBE-V04` is declared green on purpose — a docstring number is read
by no assertion, so a re-derivation is the *only* thing that can falsify it, which is precisely why
`IMPL-04`'s DoD asked for the command.

---

## Per-card verification

### IMPL-01 — Give a Node revert probe a legal spelling ✅

**Status:** The repair rests on a claim about the runner rather than about the code, and the claim
holds in every shape this verifier could construct. The corpus now reconciles to the runner's own
figure exactly. Two defects sit inside the anchor test itself; both are latent, neither is a DoD
bullet, and both are recorded below as findings.

**The claim, tested independently.** Six fixtures on Node v22.22.3, each forcing one failure and read
straight off the TAP output:

| Shape | What the reporter printed |
|---|---|
| `await t.test('asset', …)` inside a root | `not ok 1 - asset` **and** `not ok 1 - a parent test with a nested one word subtest here`, `failureType: 'subtestsFailed'` |
| two levels deep, `t2.test('fig', …)` | all three lines — subtest, middle, root |
| `it('capture', …)` inside `describe(…)` | the `it` **and** the describe |
| `it('generated', …)` inside `suite(…)` | the `it` **and** the suite |
| a `beforeEach` that throws | `not ok 1 - asset` with `failureType: 'hookFailed'` **and** its describe |
| a subtest the root does not `await` | both, still |
| a root `test('asset', …)` | **alone** — which is why the anchor's root half exists |

So no shape prints a failing subtest without its root, and the repair's structure is sound: a probe
reddening `asset` reddens its ten-word root too, and the honest cell has something legal to say.

**The corpus, re-derived.** 39 discovered files (three of them `test/comments/*.emulator.js`, which a
`*.test.js` glob never sees), 353 sites, 352 literal titles and 1 run-time-titled site, 0 dynamic
roots. The one template title prints twice, the one dynamic site prints four times: 352 + 1 + 4 =
**357**. This verifier's own `timeout 900 npm run test` printed `# tests 357`, and its 357 `ok`/`not ok`
lines are 353 at indent 0 plus exactly `generated`, `asset`, `capture`, `fig` indented. Comparing the
two *sets*, the only differences are TAP's own `\#` escaping in two titles and the template's two
instances against its one source form. Not an off-by-one anywhere.

**DoD checklist:**
- [x] `NAMED_MEMBER`'s Python direction byte-identical — asserted directly against the blobs rather
  than read: `_TEST_ID`, `NAMED_MEMBER`, `EMPTY_SET_MARKERS`, `RAN_COUNT` and `UNESCAPED_PIPE` are
  equal strings at `ea3989d` (pre-card), `71898ab` (the repair's base) and HEAD, and the five-line
  block containing them is 364 bytes at all four commits including `e17eb71`. The report's own
  phrasing — "360 vs 360 bytes … against `HEAD~2`" — names no delimiter for "the Python block" and no
  span this verifier tried reproduces 360; the substance it claims is nevertheless true and is
  measured here more strongly, against the pre-card commit rather than a commit inside the repair.
- [x] A second admitted vocabulary derived from what the reporter prints — met. The corpus is now the
  runner's, cross-validated to 357; `NODE_DISCOVERY_PATHSPECS` is node's own default discovery and
  `test_a_node_test_row_may_name_its_reddened_titles` keys off the row's `Command` cell.
- [x] Both fixtures land, each asserted individually under `subTest` — `("names its reddened titles",
  …, [])` and `("names none of them", …, [silent])`, two `subTest` blocks in one test.
- [x] The bare-count control and the refusal-code cell still rejected —
  `test_the_node_vocabulary_narrows_nothing_it_widens` asserts all three offenders *with* the Node key
  present: `14 reddened, 9 predicted`, the `mutation-failed:` cell, and a lone backticked identifier.
  `test_the_node_vocabulary_reaches_only_a_node_test_row` keeps a `python3 -m unittest` row and a
  Command-less table on the strict vocabulary.
- [x] A revert probe — `PROBE-V01`, `PROBE-V02`, `PROBE-V03`, all `match` under the mandated CLI.
- [x] `python3 -m unittest tests.test_runtime_execution_contract` → `Ran 73 tests`, `OK`.

**Tests:** Unit ✅ — the module went 70 → 71 on this card (`e17eb71`) and to 73 through the iv2 round's
`b35377a`; the over-claiming `test_node_title_members_admits_every_title_the_node_suite_declares` is
gone from the tree, as the report says.

**Edge cases:**
- ✅ A dynamic title at **root** level fails closed — `title_is_admitted(None)` is `False` and roots are
  checked, so it would be named rather than silently dropped. `PROBE-V03` proves the dynamic-site
  floor is not vacuous.
- ⚠️ 20 real module-level roots are outside the root check — `IV-01`.
- ⚠️ A file that fails to load prints its own path, alone, and that cell is deliberately refused —
  `IV-02`.

**Architecture:** ✅ One file, the one the card names.

**Notes:** The two findings are worth separating from the verdict. Neither is a DoD bullet, both are
latent today, and the round's central judgement — that no sound *cell-level* rule exists for a
one-word title, so the soundness has to come from the runner — is correct and now independently
measured. What is wrong is the reach of the guard that carries it.

---

### IMPL-02 — Make a claimed probe produce a table a third party can re-run ✅

**Status:** Re-measured because its declared scope changed, and it survives the change: the subject
set tripled and every subject passes.

**Why it was walked at all.** `952bd61` edits `tests/test_report_content_contract.py`, which is this
card's declared `Files`. The skill's re-measurement rule is *scope changed since the commit the
previous verification evidences*, not *attempted*, and `git diff --name-only 95741b8..58264b5` names
that file. Abstaining here would have been the wrong reading of `not checked`.

**DoD checklist:**
- [x] The guard exists and its subject set is derived — 3 post-rule subjects (the 0402 report, the
  0618 report under test, and the iv2 round's 0618 report), 47 pre-rule.
- [x] "Claims probe evidence" still derived rather than listed, ancestry gate intact, waivers
  self-invalidating — all three maps remain empty and the waiver shape check is now shared
  (`waiver_finding_reference`, added by the iv2 round, not by this one).
- [x] Floors rather than equalities, with a parser-stopped-matching message.
- [x] `python3 -m unittest tests.test_report_content_contract` → `Ran 61 tests`, `OK`.

**Notes:** The guard has, for the first time, a subject that *is* the artifact under verification.
That is the design working: the 0618 report carries the `## Probe results` table the rule demands, and
the rule read it in the same run that verified it.

---

### IMPL-03 — Make the Goal tuple comparable in every implementation report ✅

**Status:** Re-measured for the same reason as `IMPL-02` and unchanged in outcome.

**DoD checklist:**
- [x] All five labels asserted over a derived subject set — 3 post-rule subjects, 0 missing labels,
  71 pre-rule.
- [x] Labels, not values — the invocation-contract validation above is where the values were
  compared, by this verifier, exactly as the card intended.
- [x] `python3 -m unittest tests.test_report_content_contract` → `Ran 61 tests`, `OK`.

---

### IMPL-04 — Correct the escaped-pipe figure a shipped test now publishes ✅

**Status:** The missing half landed. The command is recorded, it runs as written, and it produces the
published figure at the commit the docstring names.

**The reading, run verbatim.** The 0618 report's command, copied character-for-character and executed
from the repository root, returns:

| Commit | Recorded command (`raw:` reading) | The reading the docstring names (`_cells` vs an escape-aware split) |
|---|---|---|
| `ea3989d` — the commit the docstring names | 225 rows / 71 files / 532 occurrences | 225 / 71 / 532 |
| `dcc014d` — the commit the report names | 225 rows / 71 files / 532 occurrences | 225 / 71 / 532 |
| `58264b5` — HEAD | 226 / 72 / 533 | 226 / 72 / 533 |

The growth at HEAD is one row in one new file — the iv2 round's own implementation report — which is
exactly the "a later commit can only grow" the docstring states, so it is not a contradiction.

**DoD checklist:**
- [x] The docstring carries the measured figure and names its reading.
- [x] The figure is re-derived and **the command is recorded in the implementation report** — this is
  the bullet the 0450 head measured missing; it is present, and it is re-runnable by a third party.
- [x] Point-in-time measurement stated and the commit named.
- [x] `python3 -m unittest tests.test_finding_guard` → `Ran 225 tests`, `OK`.

**Tests:** ✅ `PROBE-V04` green control, `ran=225/225`.

**Notes, not defects.** Two things about the recorded command are worth writing down where the next
reader will meet them, and neither is enough to hold the card open. It implements the *raw* reading —
lines starting with `|` that contain `\|` — and labels its own output `raw:`, while the docstring
names the `_cells`-versus-escape-aware-split reading; the two agree at every commit measured above,
but the command does not, strictly, falsify the sentence the docstring writes. And it splits
`git ls-files "*.md"` on whitespace, which is the exact shape `CLAUDE.md` records as silently wrong
for a path containing a space; no tracked `.md` path has one today (706 records, `-z` and whitespace
splitting identical), so it is latent.

---

### IMPL-05 — Stop the README publishing floors that are inert — not checked

**Status:** Abstention. `design-prototype/tools/README.md` and
`design-prototype/tools/test/quality/readme-quality-floors.test.js` are absent from
`git diff --name-only 95741b8..58264b5`, so the 0450 head's `verified` stands and this pass records no
opinion. `not checked` is outside the downgrade rule.

---

## Holistic audit

### Consistency across cards — ✅

`IMPL-02`/`IMPL-03`'s guards and `IMPL-01`'s vocabulary now meet on one artifact — the 0618 report is
a subject of both guards and carries the probe table whose *rows* `IMPL-01`'s rule polices. Nothing
conflicts: the report's rows name Python test ids, which the unchanged Python direction admits.

### Regressions — ✅

Both documented gate blocks were run whole over the merged tree with this report staged and Node 22
first on `PATH` for both.

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | `Ran 1126 tests in 770.216s`, `OK` — 1126 is the count that proves Node 22 was selected; on ambient Node 26 a class-level skip hides four tests and the suite still prints `OK` |
| four coverage floors (`finding_guard` 91 / `tools/*` 83 / `scratch_workspace` 83 / phase contract 85) | rc 0 / rc 0 / rc 0 / rc 0 |
| `python3 references/finding_guard.py check --root . --base HEAD` | `ok (617 findings, 397 cards, 134 open); compared 613 of 613 artifacts against the base`, rc 0 |
| `python3 tools/skill_payload_budget.py` | rc 0 |
| `ruff format --check` / `ruff check` / `mypy` / `shellcheck` | rc 0 / rc 0 / rc 0 / rc 0 |
| `timeout 900 npm run test` | `# tests 357 / # pass 353 / # fail 0 / # skipped 4` |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 |

No card an earlier committed report marked `verified` is downgraded here, so no `IV-nn` carries a
regression.

### Missed aspects — ⚠️

The 0450 head's `IV-02` (💡 low, the waiver `finding` value with no `#`) was fixed in this same tree
by `952bd61` — but under the **iv2** guide, not this one. It is closed by that round's verification,
not by this report, and this report claims nothing about it.

### Implementation cleanliness — ✅

No debug residue, no commented-out code, no TODO added. The removed test is removed, not renamed. The
report's `## Follow-up` correctly declines to edit `impl-verify/SKILL.md` from a card whose file list
does not name it, and states the 15 B of headroom that makes the carry a separate piece of work.

### Quality metrics — ✅

One whole-suite coverage run, not two: the coverage form is the documented command and no selector or
environment guard was substituted. All four floors rc 0.

### Security & performance of new code — ✅

Test-only changes. `node_title_sites` is a linear scan over a bounded file set; the anchor's ancestor
lookup is quadratic in sites per file but runs over one dynamic site.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Guard gap | ⚠️ med. | IMPL-01 | `tests/test_runtime_execution_contract.py` — `node_title_sites`, and the `roots = [site for site in sites if not site.receiver]` line of `test_every_reddened_set_the_node_runner_can_print_has_a_legal_cell` | The root/subtest split is `receiver == ""`, and `NODE_TITLE_CALL`'s optional `identifier .` prefix spans a newline, so a module-level `test(` whose preceding **comment sentence ends in a word and a full stop** is recorded with that word as its receiver and classified as a subtest. Measured at HEAD: 351 column-0 `test`/`it`/`describe` calls with a literal title, 331 classified as roots — **20 real roots the root half of the anchor never reads**, among them `converter-policy.test.js:70` (comment ends "…merely a defined one.") and `readme-quality-floors.test.js:27` ("…and reddens this test."). The anchor is the only thing holding `NODE_TITLE_MIN_WORDS` down, and its root half is the half that must be exhaustive: a root prints alone, so an unadmitted one has no legal cell at all. Latent today — all 20 titles are 9 words or longer — and invisible to both floors, because `NODE_TITLE_FILE_FLOOR` counts files and `NODE_TITLE_CORPUS_FLOOR` counts sites, and a misclassification moves neither. | Do not widen the regex to a JavaScript parser. Bound the optional receiver prefix to the call's **own source line**: the `\s*` on either side of its `.` is what lets `one.` on the comment line above bind to `test(` on the line below, and `[^\S\n]*` in both places ends it. Then add the non-vacuity assertion the corpus can carry — the count of column-0 title calls equals the count of sites the extractor calls roots — because that equality, not a floor, is what any future prefix shape fails against. |
| IV-02 | Over-claiming guard name | 💡 low | IMPL-01 | `tests/test_runtime_execution_contract.py` — the name and docstring of `test_every_reddened_set_the_node_runner_can_print_has_a_legal_cell`, and `NODE_TITLE_MIN_WORDS`' comment ("a cell naming the whole reddened set always carries an admitted member") | Not every reddened set the runner can print carries one. A file whose module load throws is reported by `node --test` as a single root-level `not ok 1 - <file path>` with no ancestor — measured on Node v22.22.3 — and a path is one word, so `node_title_members` refuses it; `test_the_node_vocabulary_narrows_nothing_it_widens` pins that refusal deliberately with `` `converter-policy.js` ``. A hand-measured Node probe whose payload breaks an import therefore has a real, non-empty reddened set and, once again, no legal spelling — the original `IV-04` defect surviving in a narrower class. The judgement that such a run is a non-measurement is defensible, but `tools/probe_runner.py`'s `probed-uncollected:` refusal is unittest-only and reaches no Node probe, so nothing in the toolkit turns that judgement into the row's verdict. | Cheapest honest repair is words, not code: say in the constant's comment and the test's docstring that the invariant covers the titles of *tests*, and that a file-level load failure is a non-measurement whose row is `refused` with an empty set, not a reddened one. If the class is to be admitted instead, key it on the `Verdict` cell (`refused`) rather than on the reddened cell's shape, so the `converter-policy.js` control keeps biting. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md#IV-01` | the number of module-level `test`/`it`/`describe` calls with a literal title that the anchor's root set actually contains | From the repository root run this exact one-line script; it needs no fixture, writes nothing, and carries no literal pipe so it survives this cell verbatim: `python3 -c "import sys,subprocess,pathlib,re;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as T;C=re.compile(r'^(?:test'+chr(124)+'it'+chr(124)+'describe'+r')\s*\(\s*[\x27\x22\x60]',re.M);r=[p for s in T.NODE_DISCOVERY_PATHSPECS for p in subprocess.run(['git','ls-files','-z','--',s],capture_output=True,text=True).stdout.split(chr(0)) if p];t={x:pathlib.Path(x).read_text(encoding='utf-8') for x in sorted(set(r))};c=sum(len(C.findall(v)) for v in t.values());roots=sum(1 for x,v in t.items() for s in T.node_title_sites(x,v) if not s.receiver);print('module-level calls:',c,'/ checked as roots:',roots,'/ real roots the check never sees:',c-roots)"` | `module-level calls: 351 / checked as roots: 331 / real roots the check never sees: 20` |
| `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md#IV-02` | whether the name `node --test` prints for a file that fails to load is admissible in a `Reddened (set difference)` cell, and whether anything in the module ties that case to a verdict | With `/usr/local/opt/node@22/bin` first on `PATH`, from the repository root, run this exact one-line script — it builds its own fresh disposable root with `tempfile.mkdtemp()` and writes nothing into the repository: `python3 -c "import sys,subprocess,pathlib,tempfile;sys.path.insert(0,'.');import tests.test_runtime_execution_contract as T;d=tempfile.mkdtemp();pathlib.Path(d,'broken.test.js').write_text('throw new Error(1);'+chr(10));out=subprocess.run(['node','--test','broken.test.js'],capture_output=True,text=True,cwd=d).stdout;name=[l.strip()[len('not ok 1 - '):] for l in out.splitlines() if l.strip().startswith('not ok 1 - ')][0];print('node prints:',repr(name),'/ admitted by the Node vocabulary:',bool(T.node_title_members(chr(96)+name+chr(96))))"` — then run `grep -n refused tests/test_runtime_execution_contract.py` and read whether any of its hits ties a `Verdict` cell to what a `Reddened` cell may hold. | `node prints: 'broken.test.js' / admitted by the Node vocabulary: False`, and all 4 `refused` hits are about title admission, none about a verdict |

Here the Observable is each finding's own symptom, not `IMPL-01`'s Definition of done, which
`## Card verification` already covers.

---

## Recommendation

- ⚠️ **New target IV planning required** — this report emitted `IV-01` and `IV-02`. Every guide card
  is closed on the cumulative chain, so there is no repair set and no selective `/start-impl`. Run
  `/impl-guide docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md medium`
  in-package, preserving floor `medium` and profile `default`. `IV-02` is 💡 low and falls below that
  floor; it stays open deliberately, exactly as `…-0805-verify-report-20260819-0241.md#IV-01` does.

The guide's own `### After the wave` step is now unblocked and unchanged: a second `/impl-verify` on
`docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md` re-measures `IMPL-05` and
`IMPL-37` and closes `v12#CR-26` and `…-1752-verify-report-20260818-2233.md#IV-01`. `IMPL-37`'s
remaining bullet is `IMPL-01` of this guide, which is `verified` above.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- ADD: a Node `test`/`it`/`describe` call at column 0 can be misread as a subtest. `NODE_TITLE_CALL`'s
  optional `identifier .` prefix spans a newline, so a comment sentence ending "…one." immediately
  above a `test(` supplies `one` as the receiver. Twenty real roots are affected today. Any Node
  source scan that distinguishes root from subtest by a receiver prefix must bound that prefix to the
  call's own line.

### Pattern Clarifications
- *Gotchas* → the recorded rule "a probe's command must be executable as written" has a sibling worth
  stating: **a derivation command recorded in a report must implement the reading the artifact it
  defends actually names.** `IMPL-04`'s command answers the right number by a different route (a raw
  `\|` line scan rather than the `_cells`-versus-escape-aware-split difference the docstring names).
  The two agree at every commit measured, which is exactly why the divergence would be invisible on
  the day it appears.

### New Patterns to Document
- When a guard's subject set is derived by classification rather than by enumeration, assert the
  classification against an independent count of the same population. A floor on the *total* cannot
  see a misclassification, because the total does not move — which is how 20 roots left the root check
  with `NODE_TITLE_FILE_FLOOR` and `NODE_TITLE_CORPUS_FLOOR` both green.

## Next step

Run the `/impl-guide … medium` command in `## Recommendation`, then independently verify that IV guide.

## Handoff
- Source: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-impl-report-20260819-0618.md`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0450.md`
- Scope: `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-01`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-02`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-03`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-04`, `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314.md#IMPL-05`, IV-01, IV-02
- State: `verified`
- Evidence: `58264b55524362e8c908a93cdfdb8d9c5f53600e`; both documented gate blocks whole, with this report staged — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1126 tests`, `OK`; `python3 references/finding_guard.py check --root . --base HEAD`; `timeout 900 npm run test` → `# tests 357 / # pass 353 / # fail 0 / # skipped 4`; four managed revert probes under the sole generic CLI, three `match` and one declared green control, one owner closed `{"clean": true}` and the post-join audit zero
- Next: `/impl-guide docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-verify-report-20260819-0202-impl-guide-20260819-0314-verify-report-20260819-0700.md medium`
