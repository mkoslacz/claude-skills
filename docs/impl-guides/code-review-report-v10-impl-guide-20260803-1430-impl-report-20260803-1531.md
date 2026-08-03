# Implementation Report — closing the whole remaining v10 backlog, with three addenda

## Summary

- **Source guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`
- **Source guides (addenda, executed as one round):**
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md` (IMPL-28..IMPL-31),
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md` (IMPL-32),
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md` (IMPL-33..IMPL-35)
- **Source reports:** `docs/audits/code-review-report-v10.md`,
  `docs/audits/operator-findings-20260803-1410.md`, `docs/audits/operator-findings-20260803-1413.md`,
  `docs/audits/operator-findings-20260803-1424.md`, `docs/audits/operator-findings-20260803-1435.md`,
  `docs/audits/operator-findings-20260803-1440.md`, `docs/audits/operator-findings-20260803-1448.md`,
  `docs/audits/operator-findings-20260803-1454.md`,
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1211-verify-report-20260803-1357.md`,
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md`
- **Result commit:** round commits `0faf8af`, `0a822e5`, `cc3ca4d`, `c48a064`, plus the integration
  and version-bump commits recorded in `## Round commits` below
- **Toolkit version:** 5.7.0 (bumped from 5.6.0 this round, operator-approved)
- **Runtime and workspace mode:** Claude Code; **shared working directory**
- **Baseline tests:** 150 Python, 83 Node
- **Final tests:** 202 Python (+52), 89 Node (+6)
- **Branch coverage (changed files):** `references/finding_guard.py` 84% (floor re-set to 82%),
  `tools/*` 95% (floor re-set to 47%)
- **Mutation score (changed files):** N/A — no mutation tool is configured. Nine cards ran a
  hand-built revert or mutant probe instead; each is recorded under its card.
- **Total cards:** 35 | ✅ 35 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. The pre-launch scan found no two cards describing one
  root cause. Five cards (IMPL-25, IMPL-28, IMPL-29, IMPL-30, IMPL-32) are one *rule* split across
  three files by design, and the guides already assign them to a single agent in a fixed order —
  which is the merge, planned rather than discovered.

## Runtime resolution

**Detection.** Two calls in this session launch a sub-agent, and they differ in exactly the
parameter this round cared about. Recording both is `IMPL-29`'s rule applied to its own execution:

| Call | Isolation | Per-agent model | Per-agent effort | Cost |
|---|---|---|---|---|
| general sub-agent launch | yes (worktree) | yes | **no** | none |
| scripted multi-agent orchestration | yes (worktree) | yes | **yes** | requires an explicit user opt-in |

The orchestrator used the first, on the operator's stated decision. The second would have bought
per-card effort; its cost is an opt-in the operator did not give, and stating that cost rather than
silently avoiding it is what `IMPL-29` requires.

**Workspace mode: shared working directory.** Verified, not assumed: `git config core.symlinks`
returns `false`, so a worktree checkout materializes each of the 18 `{skill}/references` symlinks as
a 13-byte text file and fakes the symlink-contract failures. Isolation is offered here but would be
faked, so every agent prompt stated the real mode and carried the shared-directory commit rule
verbatim. No agent committed; the orchestrator made every commit and integrated serially.

**Tier resolution — model and effort, per card.** Orchestrating session: **Opus 5 at `xhigh`**,
operator-set. Because the chosen call carries no effort parameter, that session effort *is* the
effort half for every agent — the reframing `IMPL-28` landed mid-round.

| Tier | Resolved combination | Agents |
|---|---|---|
| `economy` | Haiku 4.5, **no effort parameter** (first-listed) | 1, 2, 3, 4 |
| `standard` | Sonnet 5 at `xhigh` (first-listed) | 5, 6, 7, 8, 9, 10, 11, 12, 17, 19 |
| `high` | Opus 5 at `xhigh` (first-listed) | 13, 14, 16, 18 |
| `high` | **Fable 5 at `xhigh`** (escalated, named reason) | 15 |

Agent 15's escalation is the round's only one. The named reason from the calibration table:
`IMPL-26` **resolves genuine design ambiguity the guide left to the executor** — its DoD offers two
routes and instructs the executor to pick one and finish it. Every other `high` card ran on the
cheaper first-listed Opus 5.

**`IMPL-32`'s worked check, against the shipped table.** Could one session-wide effort express a
round mixing `economy` and `high`? **Yes — but only by luck.** A single value expresses one point on
the effort axis. `xhigh` sufficed only because `economy`'s first-listed model takes no effort
parameter at all, so the one value had to satisfy the `high` row alone. Had `economy` resolved to
its alternate (Sonnet 5 at `low`), the round would have needed `low` and `xhigh` simultaneously and
could not have expressed both. The same holds across the whole GPT-5.6 column, where `high` and
`standard` are the same model at two different efforts. No tier degraded this round.

**Agent bases.** All 19 agents reported HEAD before doing any work, and every report matched the
expected base for its round: Round 1 `07c43e7`, Round 2 `0faf8af`, Round 3 `0a822e5`, Round 4
`cc3ca4d`. **No mismatch occurred**, so no agent was stopped.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-1` | implemented | `0faf8af`; scratch-repo fixture: invalid UTF-8 under `docs/audits/` makes `check` and `open` exit non-zero naming the path, no traceback |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-2` | implemented | `0faf8af`; injected slow subprocess → error naming the timed-out git subcommand |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-3` | implemented | `0faf8af`; `_validate_scope` docstring states assumption, consequence and why no check was added |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-4` | implemented | `0faf8af`; F6 fixture passes on the shipped `FENCE`, and the any-rest mutant reddens **this test alone** (probed in a scratch copy) |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-5` | implemented | `0faf8af`; `doctor.sh` and `setup.sh` use the identical quoted form; shellcheck clean |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-6` | implemented | `0faf8af`; `test_required_field_in_body_but_not_frontmatter_fails` — body-line `key: value` now fails, frontmatter still passes |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-7` | implemented | `0faf8af`; quoted-string diff proves every user-facing Polish string byte-identical |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-8` | implemented | `0faf8af`; `MCP_REMOTE_SCRIPT` has no reader; `doctor.sh` output byte-identical |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-9` | implemented | `0faf8af`; scratch violation in `quality/evidence-utils.js` fails `format:check`, then reverted |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-10` | implemented | `0faf8af`; `minimum_tests` 52 → 83, fixture floor kept independent |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-11` | implemented | `0faf8af`; `"./docs"` — root excluded, nested fixture `docs/` now swept (91 → 97 files). See Deviations. |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-12` | implemented | `0faf8af`; `ruff==0.16.0`, `mypy==2.3.0`, `coverage==7.15.2`, all measured on this tree |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-13` | implemented | `0faf8af`; additive `concurrency` block on `${{ github.workflow }}-${{ github.ref }}` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-14` | implemented | `0faf8af`; five families re-measured, over-count recorded as a deliberate decision in `what_is_measured` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-15` | implemented | `0faf8af`; trigger appears exactly once; behaviour suite and payload budget green |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-16` | implemented | `0a822e5`; three fixtures; reverting reddens **only** the new multi-guide test |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-17` | implemented | `0a822e5`; `strict = true` passes with no source change; `tests/` measured at 66 errors and deliberately excluded |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-18` | implemented | `0a822e5`; `git diff --stat` = 1 file, 1 deletion; valid JSON; `cp`/`cd` untouched with the operator question raised |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-19` | implemented | `0a822e5` + integration fix; scratch `.js` in `templates/` fails `INVENTORY_UNFLOORED` through the real `npm run test:coverage` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-20` | implemented | `0a822e5`; 5 paraphrases, 3 route, 2 recorded as measured `known_limit`; threshold unchanged |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-21` | implemented | `0a822e5`; moved-repo fixture removes stale links; foreign resolving link untouched; revert reddens only the new test |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-22` | implemented | `0a822e5`; floors re-measured on the integrated tree (82/47); scratch probe collapses to 13% and fails loudly |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-23` | implemented | `0a822e5`; `references/severity-mapping.md` covers six vocabularies; cited once from `impl-guide` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-24` | implemented | `cc3ca4d`; scratch nineteenth skill citing target-less reddens the citation-derived sweep; all four citing lines probed |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-25` | implemented | `cc3ca4d`; notation checker finds 4 bare ranges in the committed 1211 guide, 0 in the 1430 worked example |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-26` | implemented | `cc3ca4d`; exemption route, decided on measurement; `TARGET_EXEMPTIONS` never lifts the hard cap and fails when stale |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#IMPL-27` | implemented | `c48a064`; test count 202 → 202, per-module counts identical; `load_guard` defined once |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-28` | implemented | `cc3ca4d`; adapter no longer calls the inherited effort a degradation; `start-impl` requires the orchestrator's own model and effort pre-launch |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-29` | implemented | `cc3ca4d`; Step 1 enumerates every launch call; vendor-neutrality test still green |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-30` | implemented | `cc3ca4d`; DoD grep finds the `max()` wording in exactly one file; planting a fourth home in an unrelated skill reddens the sweep |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#IMPL-31` | implemented | `0a822e5`; `impl-verify/SKILL.md` unchanged and its citation now resolves; line survived Round 3 |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md#IMPL-32` | implemented | `cc3ca4d`; both coordinates resolve per card; worked check recorded above |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-33` | implemented | `cc3ca4d`; 14/14 new assertions red on revert; a malformed decision report yields zero errors without the parser |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-34` | implemented | `c48a064`; `impl-guide` proposes and never writes; `open-threads` verified against a tree containing a rejected finding |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#IMPL-35` | implemented | `c48a064`; `docs/audits/operator-decisions-20260803-1512.md`; open 40 → 35, set difference is exactly the five confirmed refs |

Fix level: every card was 1–2 occurrences and fixed inline, except IMPL-27 (shared mechanism,
3 occurrences of `load_guard`) and IMPL-19/IMPL-23/IMPL-33 (new shared mechanisms the cards
specified).

## Round commits

| Round | Base | Commit | Agents | Cards |
|---|---|---|---|---|
| 1 — `economy` | `07c43e7` | `0faf8af` | 4 parallel | IMPL-1..IMPL-15 |
| 2 — `standard` | `0faf8af` | `0a822e5` | 9 parallel | IMPL-16..IMPL-23, IMPL-31 |
| 3 — `high` | `0a822e5` | `cc3ca4d` | 4 parallel | IMPL-24..IMPL-26, IMPL-28..IMPL-30, IMPL-32, IMPL-33 |
| 4 — mixed-tier round, single-tier agents | `cc3ca4d` | `c48a064` | 2 parallel | IMPL-27, IMPL-34, IMPL-35 |
| 5 — integration | `c48a064` | see below | orchestrator | re-record, gates, version bump |

Round 4 held one `high` agent and one `standard` agent. Two single-tier agents in one round resolve
independently and nothing is uplifted — the invariant `IMPL-25` protects is "no agent carries two
tiers", which held throughout. No card paid an uplift this round, so there is none to name.

## Architectural changes

- **`## Finding decisions` (IMPL-33).** The lifecycle's first closure outside an independent
  `verified` outcome. One word of vocabulary, five mandatory attributed cells, and refusals for a
  bare ID, an empty field, a duplicate row, a dangling ref, and a decision on work a live guide
  already plans. The last refusal is the load-bearing one: without it the escape hatch would become
  a silent way to drop planned work.
- **One tier rule, three homes (IMPL-25/28/29/30/32).** The planner forbids a mixed bundle, the
  adapter resolves a knowingly-kept one, the executor records it — one statement, two citations. A
  tier now resolves to a model *and* an effort, both per card, and runtime detection enumerates
  every launch call rather than asking one binary question per runtime.
- **`references/severity-mapping.md` (IMPL-23).** One authority for what a severity filter means
  against each review skill's own emitted vocabulary, with stated rules where no clean three-way
  split exists.
- **`TARGET_EXEMPTIONS` (IMPL-26).** A reviewed, dated, measured waiver mechanism modelled on the
  npm-audit policy's exception list. It lifts only the target, never the hard cap, and a stale entry
  fails the tool.
- **`tests/support.py` (IMPL-27).** One home for `load_guard`. The three copies were not verbatim —
  each registered under a different `sys.modules` key, which is load-bearing test isolation, so the
  key became a parameter rather than being collapsed to one.
- **Citation-derived guards (IMPL-24, IMPL-30).** Both new sweeps are derived from the rule rather
  than from a file list, so a skill added tomorrow is covered the moment it exists.

## Deviations from plan

1. **IMPL-11 — the guide named a syntax that does not work.** The card said to anchor with
   `"/docs"`. In ruff that matches nothing, silently un-excluding the immutable `docs/` corpus: the
   sweep went from 91 to 401 files. Measured three candidate forms and shipped `"./docs"`, which
   anchors correctly — root excluded, nested fixture `docs/` newly visible, 97 files. The card's own
   DoD was self-contradictory here (bullet 1 demanded the count stay at 90 while bullet 2 demanded
   previously-hidden files become visible); bullet 2 is the card's real intent. Recorded in
   CLAUDE.md's Gotchas.
2. **IMPL-22 — the card's premise about its own proof was false.** Both the card and its source
   finding assert `tests/test_version_consistency.py` proves the four gate-block copies agree. It
   does not; it only compares the semver, and **no test enforced gate-block identity at all**. The
   invariant IMPL-22 propagates by hand was unguarded. Added three tests derived from the invariant
   (doc copies identical; CI runs the published commands modulo `python`/`python3`; a drift
   fixture), verified non-vacuous by breaking a copy on the live tree.
3. **IMPL-19 — the widening was enforced only incidentally.** The agent widened `INVENTORY_ROOT`,
   but `run-node-coverage.js` — the file `npm run test:coverage` actually invokes — recomputed the
   old `tools/` root locally, so the guarantee held only because an unrelated test happened to call
   the wide root. Imported the constant instead and probed with a scratch `templates/*.js`.
4. **IMPL-17 — `tests/` deliberately not added to mypy's `files`.** Measured 66 errors across four
   modules, nearly all one pattern (dynamically-assigned class attributes with no class-level
   annotation). Every fix is a source edit inside `tests/`, which was owned by other agents that
   round. Recorded as a measured decision, not an omission. `tests/` is ~4,364 LOC, not the ~2,900
   the source finding cited.
5. **IMPL-26 — exemption, not extraction, decided on measurement.** 9,255 B of the over-target mass
   is pinned inside named phase sections by two contract suites, so honest extraction reaches
   ~36.8 KB and still misses the 30 KB target by 6.8 KB. Reaching the target would mean rewriting
   those suites, which exist to keep privacy, lineage and route boundaries where they are read.
6. **IMPL-31's line was re-wrapped in Round 3.** Agent 14 moved the wrap point so the sentence is
   contiguous; the text is byte-identical and stayed in place. Verified surviving at integration.
7. **CR-42's census was wrong about two of its three claims (IMPL-27).** Git/scratch-repo helpers
   are a *pair* with different return types and carry test isolation; section extraction is two
   different algorithms, each at two occurrences. Only `load_guard` met the Rule of Three, so only
   it moved — the repository's own rule deciding against its own finding.
8. **The IMPL-30 guard was narrower than its own docstring (found at integration).** Its filter
   exempted `docs/` as "committed artifacts that legitimately quote replaced wording" but enumerated
   directories, so the 5.7.0 CHANGELOG entry describing the retired `max()` rule tripped it.
   Extended the exemption by concept and named `CHANGELOG.md`; re-proved the guard two-sided by
   planting a fourth home in a real skill.

## Warnings

- **Version-display citation now has two shapes** (IMPL-24). 17 skills use the one-line form;
  `design-prototype/SKILL.md` uses a two-line variant. Both are compliant and the guard accepts
  both by design — but this is the 2-occurrence mark on the variant class CR-06 was opened for. A
  third shape is the signal to normalize.
- **`write(root, relative, content)` is a genuinely verbatim pair** —
  `tests/test_finding_guard.py` and `tests/test_lightweight_contract.py`. Left standing at two per
  the Rule of Three; a third occurrence should move it into `tests/support.py`.
- **The record-what-the-report-must-carry list lives in two places** —
  `references/runtime-execution.md` and `start-impl/SKILL.md`'s report template. Both deepened this
  round. A third home would be `impl-verify`'s template.
- **`vault-review/SKILL.md` is 29,979 B — 21 B under target.** The next editorial touch makes it the
  second over-target skill; it must go through a reviewed `TARGET_EXEMPTIONS` entry or shrink.
- **Two measured description defects, recorded not fixed** (IMPL-20). `impl-guide`'s description is
  written entirely in internal-mechanism vocabulary — an outcome-phrased paraphrase scores it 0.0
  while `latest-changes-review` wins at 1.0. `ux-review` uses only noun forms and the matcher does
  no stemming, so an adjectival paraphrase scores it 0.155 against a 1.44 winner. Both are logged as
  `known_limit` with exact scores. Fixing them would have invalidated the measurement the same round
  recorded, so they belong in a follow-up review, not in this round.

## Operator questions raised by cards

- **IMPL-18.** `Bash(cp *)` permits any `cp` including recursive copies to absolute paths outside
  the repository, and silent overwrites. `Bash(cd *)` permits changing the persistent working
  directory anywhere, which relocates the frame every other wildcard allowlist entry operates in.
  Both left unmodified — the card says these are the operator's call, not the executor's.
- **IMPL-13.** The PR double-run (`push:` on all branches plus `pull_request:`) was deliberately not
  changed. Only the `concurrency` group was added. Whether the double-run also matters is yours.

## CLAUDE.md changes made

- **Gotchas:** removed the retired `quality/*.js` lint/format-blindness note (IMPL-9); rewrote the
  coverage-inventory gotcha for the widened `design-prototype/` root and the `INVENTORY_ROOT`
  import rule (IMPL-19); added the ruff `"./docs"` anchoring rule measured in Deviation 1.
- **Conventions:** replaced the "four skills still cite it target-less" note with the citation-swept
  truth (IMPL-24); added the allowlist-pruning rule (IMPL-18).
- **Quality gates:** branch-based floors 82/47 in all four copies (IMPL-22); the one reviewed
  payload-target exemption and its staleness rule (IMPL-26).
- **Current state:** version `5.7.0`; the `## Finding decisions` closure rule (IMPL-33).
- `AGENTS.md` and `README.md` carried the same gate block and the claim that the budget is
  "waiver-free", which stopped being true; both updated.

## Context-budget re-record (single, integration-round)

Performed once, after every SKILL.md edit had landed (IMPL-15 in round 1, IMPL-24 and IMPL-26 in
round 3, IMPL-34 in round 4), per the procedure IMPL-9 of the previous round established.

| Family | Recorded | Live | Δ | Ceiling before → after |
|---|---|---|---|---|
| review | 48,717 | **50,639** | +1,922 | 54,000 → 56,000 |
| delivery | 57,882 | **63,800** | +5,918 | 64,000 → 71,000 |
| experience | 103,504 | **105,515** | +2,011 | 114,000 → 117,000 |
| design | 46,190 | **46,190** | 0 | 51,000 (unchanged) |
| memory | 51,372 | **53,288** | +1,916 | 57,000 → 59,000 |

Every mover is a shared *reference* growing, not a SKILL.md. `review` and `memory` are both
`review-lifecycle.md`'s new decision contract; `delivery` is that plus `runtime-execution.md`'s tier
rules and `start-impl/SKILL.md`; `experience` is IMPL-24's four display targets. `design` did not
move because IMPL-26 took the exemption route and left `design-prototype/SKILL.md` byte-identical.
Ceilings follow the fixture's own headroom rule (measured × 1.10, rounded up to the next 1,000 B).
The delivery family had been left with 200 B of headroom — noise, not budget.

## Integration checks required by the plan

| Check | Result |
|---|---|
| Full gate block from CLAUDE.md, Python and Node | green |
| Four gate-block copies agree | green, and now machine-checked for the first time |
| Three homes of the tier rule agree | green — grep finds the `max()` wording in exactly one file |
| IMPL-31's line survived Round 3's edits to the same file | green — present, text byte-identical |
| `impl-verify/SKILL.md` unchanged so its citation resolves | green — no diff since Round 1 |
| Single context-budget re-record after all SKILL.md edits | done, table above |
| Retired CLAUDE.md gotchas actually removed (IMPL-9, IMPL-19, IMPL-24) | green |
| No helper defined twice | green — `load_guard` only in `tests/support.py` |
| 18 `{skill}/references` symlinks intact in the main tree | green |
| `finding_guard.py check --root . --base <round base>` over the whole round | ok — 85 findings, 82 cards, 35 open |
| Open count drops by exactly 5 after IMPL-35 | **verified by set difference, not by count** — 40 → 35, and the difference is exactly CR-27, CR-30, CR-35, CR-41, CR-43 |

## Failed / skipped cards

None. All 35 cards implemented.

`IMPL-35` was gated on the operator's explicit confirmation and would have been `blocked` without
it. The confirmation was on record — `Mateusz Koślacz, 2026-08-03`, recorded verbatim in all five
`Confirmed by` cells — so the card ran.

## Follow-up

- Run `/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md` in a new
  session to check DoD compliance with fresh eyes.
- Run `/redo-code-review` after verification — this was a 35-card round touching the guard, the
  lifecycle contract, the runtime adapter and three skills.
- The two measured description defects under **Warnings** want a review that can mint identities for
  them; they are recorded as `known_limit` today, which preserves the measurement but creates no
  addressable finding.

## Handoff

- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13,IMPL-14,IMPL-15,IMPL-16,IMPL-17,IMPL-18,IMPL-19,IMPL-20,IMPL-21,IMPL-22,IMPL-23,IMPL-24,IMPL-25,IMPL-26,IMPL-27}`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md#{IMPL-28,IMPL-29,IMPL-30,IMPL-31}`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md#IMPL-32`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md#{IMPL-33,IMPL-34,IMPL-35}`
- State: `implemented`
- Evidence: `c48a064` plus the integration commit; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → 202 tests OK, and `python3 references/finding_guard.py check --root . --base HEAD` → ok (85 findings, 82 cards, 35 open)
- Next: `/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`
