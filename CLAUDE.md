# Claude Code & Codex Skills

## Purpose

This repository is a 20-skill, review-driven toolkit for Claude Code and Codex. Review state is
plain Markdown linked by exact paths and stable IDs. A checker reading Markdown with an implementation of
CommonMark (`markdown-it-py`, a runtime dependency) derives the graph
in memory and rejects silent loss; there is no persisted graph, event store, sidecar, or receipt.

## Structure

```text
{skill}/
  SKILL.md
  references -> ../references
references/                    shared and on-demand procedures
references/finding_guard.py    in-memory lifecycle derivation and integrity gate
references/runtime-execution.md  runtime adapter: tier mapping, workspace mode, HEAD precondition
docs/audits/                   versioned reports
docs/impl-guides/              guides, implementation and verification reports
design-prototype/tools/        executable prototype pipeline
design-prototype/templates/    reusable prototype assets
brain-memory/setup/            portable memory bootstrap
tools/skill_payload_budget.py  raw invocation-size gate
version.txt                    single semver source
```

Every skill directory must have the `references -> ../references` symlink. Run `./install.sh`
after adding or renaming a skill.

## Lifecycle

`references/review-lifecycle.md` is the only shared state contract:

1. A review report owns stable finding IDs.
2. A guide cites exact report paths and finding IDs.
3. An implementation report cites the guide, card IDs, result commit, tests, and deviations.
4. A verification report independently records one outcome per card.
5. Only verification may say resolved.

`finding_guard.py` checks that every emitted finding remains addressable, every downstream ref
resolves, every verification covers its guide, and committed artifacts are not rewritten. It builds
an in-memory graph and writes no state. Do not add a registry, event log, hidden Git refs, generated
manifest, or duplicate JSON without a measured failure this check cannot expose.

Closure is an optimistic union: `verified` closes a card even when another report assigns a worse
outcome, because the union has no ordering. Git supplies the missing temporal order, so a changed
report that downgrades a card an unchanged committed report marked `verified` must emit an `IV-nn`
finding row naming each downgraded card — that row, not a mutated outcome, carries the regression
forward as open work.

The union's other direction is the closure path for a card that was `partial` for a reason a later
round repaired: run `impl-verify` on the **original** guide a second time, re-measuring that card's
own DoD against the current tree. It writes a new minute-stamped report — never an edit of the
earlier one, and never a decision row, which `discharged` would not authorize for a card that can
still converge. Measured on the `…-1108` guide: `IMPL-3` and `IMPL-4` moved `partial` → `verified` on
re-measurement, closing `OP-01` and `OP-02`, and no `IV-nn` row was owed because an upgrade is not a
downgrade.

Every emitted finding carries an expected effect (`references/review-lifecycle.md`): the observable,
how to read it, and its value at emission. An inadmissible expected effect is a defect of the
finding, not the implementation, and `outcome-review` measures it without closing or mutating any
prior outcome.

## Skill map

| Skill | Responsibility |
|---|---|
| kickstart / learn-project | establish project structure and context |
| extended-code-review / redo-code-review / latest-changes-review | full, delta, and fast code review |
| product-review | capability and roadmap gaps |
| ux-review | operability, recovery, accessibility, responsive behavior |
| conversion-review | funnel and revenue mechanics |
| legal-review | regulatory exposure and counsel handoff |
| vault-review | Obsidian-vault quality and bot root causes |
| design-prototype | clickable, brand-accurate prototype and editable `.fig` export |
| merge-reviews | presentation-only consolidation of explicit reports |
| open-threads | derived snapshot of work still open in text artifacts |
| impl-guide / start-impl / impl-verify | plan, implement, independently verify |
| outcome-review | verify that a closed finding's expected effect actually landed |
| review-cycle | emit the review-to-delivery cycle as a bounded plan; invokes no skill itself |
| session-wrap-up / brain-memory | preserve project and personal operational context |

Ownership boundaries matter: product asks whether a capability exists; UX whether it is understandable
and operable; conversion what it costs in a funnel; legal what exposure it creates; code review whether
the implementation is sound.

## Design prototype boundary

`design-prototype` is intentionally richer than the Markdown-only review skills. Preserve its current
tools, templates, stakeholder-comment loop, HTML ↔ `.fig` pipeline, Node tests, coverage ratchet,
formatter, linter, and npm-audit policy. It produces an artifact that other skills may audit.

## Shared memory

`brain-memory` resolves its local vault only from
`${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json`. Read the vault's `AI/__manifest.md`,
`AI/Working-Agreement.md`, and `AI/Owner-Profile.md` when the task requires them. Durable outcomes
are consciously distilled, routed to their canonical source, and recorded once under `AI/Sessions/`.
Never write to `Drafts/`, `Quicknotes/`, or `Dashboards/`; `Bot/Inbox/` is deliberate dispatch.
Local vault availability never implies MCP/network health.

## Conventions

- Skill instructions and repository-facing artifacts are English. Product copy may use its product language.
- Read shared references before duplicating cross-skill rules.
- A skill citing `references/version-display.md` must name its display target on that citation —
  the reference requires it, and a Markdown soft wrap counts as one line. All 20 now do;
  `tests/test_skill_behaviour.py` sweeps every `SKILL.md` that cites the reference, so a skill
  added later is covered the moment it exists.
- Reports live in `docs/audits/`; plans and delivery evidence in `docs/impl-guides/`.
- Never overwrite an older report; increment its version.
- Commit new lifecycle artifacts after the lossless check, staging no unrelated work.
- Prefer an explicit artifact path. Discovery may suggest candidates but does not manufacture identity.
- A persisting finding gets a new identity in every audit version. A card addressing one cites every
  still-open recurrence as an additional `**Source:**` ref; enumerate them with `finding_guard.py open`.
- A repeatable artifact carries a minute stamp, never a day stamp — a same-day rerun would otherwise
  rewrite a committed artifact and deadlock against the immutability guard.
- Preserve user changes in a dirty worktree and avoid broad destructive Git commands.
- For large reviews or guide execution, follow the skill's explicit parallelization plan.
- Keep generated caches outside the repository when practical.
- Prune a `.claude/settings.json` allowlist entry once the file it names retires — the entry
  keeps granting execution to anything later planted at that path.
- The launch call is itself a tier lever, checked before every round, not assumed: a call carrying
  a per-agent `effort` (this round's `Workflow`) resolves it per card; one without (`Agent`)
  collapses the effort coordinate to the orchestrator's own session-wide value instead. The choice
  is stated, never silent, and the finer call needs an explicit user opt-in to multi-agent
  orchestration — per turn, never carried over from a previous round.
  `references/runtime-execution.md` Step 2 owns the rule.
- The within-row escalation-reason list narrowed from four to two (operator-directed): the previous
  four fired on nearly every card in a review-driven toolkit. `references/runtime-execution.md`'s
  `## Advisory calibration` now allows the stronger alternative only for a prior attempt at this
  tier that produced a `failed` outcome (the re-attempt case), or a card that is genuinely
  architectural or structurally unusual, or that carries complexity a careful reading cannot
  dissolve — being important, being depended on, or verifying someone else's work is not enough. A
  reason matching most of a round's cards is evidence the reason is too loose, not that the round
  is hard.
- A failed card is re-attempted one step up, once — `economy` → `standard` → `high`, then the
  within-row alternative at `high` (where the prior `failed` outcome is itself the named escalation
  reason above). An impossible card (missing dependency, an API that doesn't exist) never
  escalates and stays terminal. `start-impl/SKILL.md` and `references/runtime-execution.md` own
  the ladder.
- Asked for the live session effort, the orchestrator can get back an answer the chosen call's
  effort parameter does not accept — a session-mode name rather than a point on the scale. That is
  **not a resolution**: record it verbatim, name it explicitly as off-scale, resolve the effort half
  to the strongest available option with the degradation stated, and resolve and name the model half
  independently. Never fold the off-scale answer into the model half to make the row look resolved,
  and never add a list of accepted effort values — `references/runtime-execution.md:51` carries none
  on purpose, because a stale list silently downgrades work. That file owns the branch.
- An implementing agent that wants to know whether the guard it just wrote can fail has a **route,
  not a ban**: its own `git clone --local` with the owned files copied in — a clone carries HEAD and
  the round is uncommitted, so an uncopied clone measures the tree as it was *before* the card —
  mutated freely and deleted afterwards. Clone rather than `git worktree`, for the `core.symlinks=false`
  reason recorded in the gotchas. The shared working directory and the recorded `## Probe results`
  row stay the integrator's alone, and the scratch clone widens nothing an agent may do in the tree
  it was launched into. `start-impl/SKILL.md` Step 4 items 10–11 own the route;
  `references/review-lifecycle.md` still owns the rule — the rule binds the checkout, not the role.
  Measured cause: two of twelve agents in one round broke the flat prohibition that preceded it,
  both disclosed, both restored, no residue — which reads as a missing route rather than two lapses.
- An autonomous loop's termination contract has four required elements — `review-cycle/SKILL.md`
  is where the pattern first landed, and any future autonomous loop in this toolkit owes it too:
  the progress measure is the open **set** `finding_guard.py open` returns, not just its count,
  because a round can close as much work as it opens; a stall condition (K consecutive iterations
  with no ref leaving the open set) ends the loop rather than iterating on a set that will not
  move; a hard round bound stops it regardless; and an optional severity floor makes the loop
  reachable at all. "Until zero" is not the default terminator because it is unreachable by
  construction — measured: the 2140 round closed 13 cards and emitted 7 new findings.
- A CLI assertion that needs a patched `subprocess.run` uses the in-process harness
  `run_guard_in_process` in `tests/test_finding_guard.py`, not `run_guard`. `run_guard` launches the
  guard as a real subprocess, so a `patch.object(GUARD.subprocess, "run", …)` made in the test
  process never reaches it — an exit code under a wedged git can only be asserted in-process. Both
  shapes stay: `run_guard` remains right wherever a real subprocess is what is being tested. The
  harness patches `sys.argv` and redirects stderr/stdout through context managers so no state leaks
  into the next test; `wedged_git("diff", …)` is the companion that times out only named git
  subcommands and passes every other call through.
- A gate whose input includes the round's own artifacts is measured with those artifacts staged,
  never only before they exist on disk: `tracked_markdown_records()` reads `git ls-files`, so an
  unstaged report is invisible to a content-level gate and a defect inside the report itself would
  ship uncaught. `start-impl/SKILL.md` and `impl-verify/SKILL.md` both state this at their report
  step — stage the report (`git add`) and re-run the full test suite with it staged before it is
  committed — because `REPORT_ROLE_NAME` matches `-impl-report-` and `-verify-report-` alike, so
  both report kinds are equally a subject of `NamedModelInReportsTests`.

## Quality gates

```bash
python3 -m coverage run --branch -m unittest discover -s tests -t .
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91
python3 -m coverage report --include='tools/*' --fail-under=83
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
cd design-prototype/tools
npm ci
npm_audit_evidence_dir="$(mktemp -d)"
NPM_AUDIT_RAW="${npm_audit_evidence_dir}/audit.raw.json"
NPM_AUDIT_STDERR="${npm_audit_evidence_dir}/audit.stderr.log"
NPM_AUDIT_STATUS="${npm_audit_evidence_dir}/audit.status"
NPM_AUDIT_NORMALIZED="${npm_audit_evidence_dir}/audit.normalized.json"
set +e
npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"
npm_audit_status=$?
set -e
printf '%d\n' "$npm_audit_status" > "$NPM_AUDIT_STATUS"
node quality/check-npm-audit.js "$NPM_AUDIT_RAW" \
  --stderr "$NPM_AUDIT_STDERR" \
  --exit-status "$NPM_AUDIT_STATUS" \
  --normalized-output "$NPM_AUDIT_NORMALIZED"
npm run test
# Node.js 22 must be selected on PATH for comparable native coverage.
npm run test:coverage
npm run format:check
npm run lint
```

`SKILL.md` target: 30,000 bytes. Hard cap: 50,000 bytes, no waivers. The target carries one
reviewed exemption, recorded with its measurement and reason in `tools/skill_payload_budget.py`
(`TARGET_EXEMPTIONS`): `design-prototype/SKILL.md` (39,579 B), whose scaffold/complete routes,
stakeholder loop, refresh workflow and use-case sections are pinned inside named phase sections
by two phase-scoped contract-test suites, so the over-target mass cannot move to on-demand
references. The tool fails when a recorded exemption goes stale. `vault-review/SKILL.md` took the
shrink rather than a second exemption when `## Expected effects` landed (29,979 → 29,554 B): its
`## TIPS FOR THE REVIEWER` section was a third restatement of rules that survive at their canonical
homes, so cutting it bought 446 B of headroom without losing a rule. Multi-area checklist detail
belongs in contiguous on-demand `references/{skill}-areas-{NN}-{NN}.md` files.

## Current state

- Version: `7.1.0`.
- `design-prototype`'s refresh template **publishes**; it never pushes. One chain, two jobs,
  `contents: read` / `pages: write` / `id-token: write`, an explicit package include list, and the
  `.fig` inside the package. The three "loop guards" the skill used to tell operators to keep intact
  guard the workflow against re-triggering *itself* and never reached the Pages build — which is why
  one push published twice for as long as that template shipped. `tests/test_prototype_refresh_workflow_contract.py`
  parses the YAML and is the first test that ever read it; migration for an existing prototype needs
  a **repository setting** change (Pages source → GitHub Actions) that no file in the prototype can
  carry, which is what makes 7.0.0 breaking.
- 20 discovered skills.
- Review areas: code 24, UX 18, conversion 28, legal 24.
- Review tracking is Markdown-authoritative with an ephemeral derived graph; the retired persisted
  graph remains recoverable from Git history.
- Known environmental limitation: new Codex hooks require manual trust; MCP status depends on
  DNS/Tailscale/SSH and is independent from local memory.
- `design-prototype/tools` pins `firebase-admin@^14` with an `overrides: {uuid: "^11.1.1"}` —
  the Google transitive deps still resolve a vulnerable `uuid` on their own (advisory 1119441),
  and npm audit's "fix: downgrade to 10.3.0" suggestion is an artifact, not a fix. Remove the
  override only when `npm ls uuid` is clean without it; the audit-policy exception list is empty
  again and must stay empty absent a reviewed entry.
- A finding the operator decided against is closed by a `## Finding decisions` row, the only
  closure outside an independent `verified` outcome. `references/review-lifecycle.md` owns the
  contract; a skill proposes rejections and never writes one itself.
- `Confirmed by` on a decision row names the operator only; the conversation identity is the
  containing minute-stamped decision report itself — unique per round, immutable, already the
  artifact `impl-guide/SKILL.md` mandates for a confirmed row — not a second value inside the cell.
  The checker enforces the row's location, its ref shape, the five-cell (six for `discharged`) and
  two-word vocabulary presence, and the no-override-of-a-planned-card rule; it never reads what a
  filled cell says, so `Confirmed by` naming the operator and `Revisit when` naming a fact rather
  than a date are both the author's rule, not the checker's.
- `discharged` is the decision vocabulary's second word and the only exception to "a rejection
  closes only work no active guide plans" — narrower than that rule, not weaker. It requires a
  mandatory sixth `Convergence evidence` cell naming exactly two exact card refs: the `verified`
  card that carries the finding's substance, and the card that cannot converge. The checker
  re-derives every structural half from the graph — both cards plan the finding, exactly one is
  `verified`, and every other card planning it is `verified` too. A card that could still converge
  and merely awaits re-verification is refused as ordinary open work; a finding no guide plans
  takes `rejected` instead. A refused discharge is dropped from decisions, so a refusal never
  doubles as the closure it refuses. First real use:
  `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md#IV-01`,
  taking the open count from 8 to 7.
- A probe's spec lives with the sibling rubric, `references/review-lifecycle.md`'s
  `## Expected effects`: the target path, a byte-exact payload (old → new, or an empty new for a
  delete), the command, and the predicted reddened set — no prose inside the payload.
  `tools/probe_runner.py` is the validating runner: before measuring anything it refuses a
  target-missing, payload-absent, payload-ambiguous, payload-inert, or predicted-test-unknown
  payload, and an undeclared-green prediction. It restores from a **working-tree** snapshot rather
  than `HEAD` — the round is uncommitted while probes run — and verifies the restore byte-for-byte,
  then reports the reddened set as a difference against that command's own baseline. Results are
  recorded under `## Probe results` in both delivery templates (`start-impl`, `impl-verify`),
  retiring the ad-hoc `## Integrator probe execution` heading. Measured this round: 10 probes, 10
  match, tree restored byte-for-byte every time, three of them on scoped commands
  (`ran=103`, `ran=103`, `ran=23`).
- Every emitted finding carries an expected effect: the observable, how to read it, and its value
  at emission (`references/review-lifecycle.md` `## Expected effects`). The guard enforces the
  shape **only where the section is present** — presence-gating is deliberate and load-bearing,
  because every committed report predates the obligation and the immutability guard forbids
  repairing them; an unconditional rule deadlocks with no legal repair. The forcing function for
  new reports is the templates (all ten emitting skills carry the section) plus the Property 6
  sweep, not the parser.
- `outcome-review` measures those observables against the current artifact and emits `EFF-nn`
  rows. It closes nothing, reopens nothing, and mutates no earlier outcome — an unmet effect
  travels forward as a new finding, the same mechanic as the `IV-nn` downgrade rule.
- `design-prototype` now has an on-demand home for its review-page and comment-loop documentation:
  `references/design-prototype-review-pages.md`, cited **conditionally** from PHASE 7, PHASE 11 and
  PHASE 12. That move is what took the `design` family from **24 B** of headroom to 1,119 B without
  the ceiling moving at all, and it is where further documentation of those pages belongs — the
  mandatory path pays for none of it. Reviewer-facing chrome (panel, sign-in surface, review hub,
  the three review pages) is a **third** language bucket, always English regardless of the product's
  language; the guard sweeps the shipped templates for Polish/Hungarian/Romanian diacritics and
  proves "not translated into one of three named languages", not "is English".
- Review Cycle accepts a direct English or Polish change brief when it names a target and independently
  checkable outcomes: it emits one English `OP-nn` source row per outcome before normal planning;
  references are optional evidence, legacy refs remain outside the first guide until the scope gate,
  and both manual and Goal handoffs re-plan from the latest verification report.
- Stakeholder comments are anchor-first and fail closed at browser, Admin, and Firestore boundaries.
  The only deletion authority is `allowed/{exact verified email}.user == "owner"`; deletion persists
  `deleting`, removes messages before the parent, retries safely, and relies on authoritative document
  nonexistence rather than a limited-query removal. The Node 22 coverage parser accepts both `ℹ` and
  `#` native test-report prefixes; emulator tests own their Java-backed lifecycle.
- The demo panel **navigates**; it renders no review content. `sheetConfig`, `addContentSheet`,
  `renderChangelog` and `renderUsecases` are gone, `pageLinkConfig` builds one button per configured
  page, and the pinned invariant is that `proto-tools.js` contains **zero** `global.fetch(` call
  sites — a fetch reappearing there is the second, cramped rendering coming back.
- Open review backlog lives in the graph, not here — `finding_guard.py check` prints the open
  count on every run; `open` lists the exact refs.
- **The toolkit is usable on a real repository, and that is measured rather than asserted.**
  `tests/test_foreign_repo_gate.py` builds a repository from scratch and runs the shipped `check`
  against it: one open finding derived, a lifecycle table hidden in an HTML comment closing nothing,
  a Polish (NFC) report filename reached like any other, a dangling source ref refused, a rewritten
  committed report refused. It is the **only** suite here that measures the toolkit against
  something other than the toolkit's own corpus, and that absence is why every production-facing
  defect so far surfaced through an adversarial audit instead of a gate. It was written red — the
  hidden-table case printed `ok … 0 open` at `d9b177e` — and reverting `QUOTED_BLOCKS` still
  reddens exactly that case. Add to it whenever a finding is about what an operator's repository
  meets, not about this repository's own rigour.
- Audit v11 → v12 → the seven-card round closed the fence subject and the layer under it. What
  survives as knowledge, not history: a rule about **fence structure** no longer exists here
  (`_read_markdown` is markdown-it's block pipeline), and the two rules that replaced it were both
  wrong once and are now measured — `_visible_lines` takes **content**, never a pre-split list, and
  `QUOTED_BLOCKS` holds `fence`, `code_block` **and `html_block`**. Both defects were the same
  shape: the guard answering "is this line content?" with a rule of ours after the round that was
  supposed to remove exactly that. Independent verification of the seven cards returned 7/7
  `verified`, 32/32 DoD, no downgrade; open findings went 199 → 183.
- Lifecycle identity has one reader-visible representation: CommonMark first identifies quoted
  blocks, then `_reader_visible` masks HTML comments and strikethrough without moving source-line
  positions. Every identity parser and naming-cell residue consumes it; never add a separate
  comment/strike stripper at one call site.
- A preview command read from either `prototype.json` or `package.json` is project-supplied
  execution. Containment and a pinned Node executable narrow the manifest route but do not replace
  per-invocation opt-in (`--allow-package-scripts` or `REFRESH_ALLOW_PACKAGE_SCRIPTS`); the single
  refresh execution site enforces the marker on both plans.
- `test_ci_runs_the_lossless_guard` derives the named workflow step and fail-closed extracts each
  physical `base=` assignment without executing shell text. Keep the four approved values together
  with mutation cases; a new shell form must be rejected, not ignored by a narrower regular expression.
- Persisting at medium since v10: the `comments.js` split (deferred by triage, still 1,403 LOC).
  The `.claude/settings.json` breadth is **closed** — `cp *`, `cd *` and the broad `find *` are
  gone, `git stash*` is narrowed to its reversible subcommands, and a test now reads both the live
  settings and `references/baseline-allowlist.md`. That absence of a test was the reason the
  breadth half outlived a round that fixed its stale-entry sibling: nothing in the repository read
  its own allowlist.

## Gotchas

- A verdict or finding table a skill writes into a target project's `docs/audits/` either mints a
  permanently open finding with a Handoff or is an INACTIVE artifact without one; write claim
  verdicts under `docs/context/` instead. [OP-04]
- **The chained artifact naming scheme has hit the filesystem, and this is the first thing to fix
  before any long iterative cycle.** Each lifecycle hop appends `-{role}-YYYYMMDD-HHMM` (25–28 B) to
  the previous artifact's name. A fresh repository gets **seven clean hops**; hop 8 lands at 236 B
  and is writable only by composing the file elsewhere and moving it, because the ordinary editor
  path writes through a `<name>.tmp.<pid>.<hash>` sibling ~20 B longer; hop 9 computes past 255 B
  and **cannot be written by any means**. Measured, not predicted: the `…-1800` verification report
  failed with `ENAMETOOLONG` on its first write. The chain grows only when a round **re-plans from a
  verification report** — an ordinary review → guide → impl → verify costs two hops and a new
  `code-review-report-v{N+1}.md` resets it, so a normal project never approaches this. The fix
  cannot be planned in-chain: the guide that would repair it is itself unwritable. Start it from a
  short-named operator-findings report, and floor the longest tracked path component with a test.
- **`python3 -m pip install …` does not survive an externally-managed interpreter**, which is the
  default for Homebrew Python and for most Linux distributions since PEP 668. All three publishers
  of the install command now name the right *interpreter* (`IV-16`), and on this machine the command
  still fails: `/usr/local/bin/python3` is Homebrew 3.14 with `EXTERNALLY-MANAGED` present and there
  is no `python-markdown-it` formula. A new adopter therefore reads a correct message, follows it
  exactly, and still has a guard that will not start. The messages are not wrong — they are
  incomplete about a case that is now the majority. **Measured alternatives:** `--user` is blocked
  too, so pip has no route that does not break something; `--break-system-packages` works but writes
  into an interpreter `brew upgrade python` will later disturb. The clean answer touches nothing
  system-wide — a dedicated venv plus `PYTHONPATH` at its `site-packages`, verified importing
  `markdown_it` 4.2.0 under the untouched Homebrew `python3`, reversible by deleting the venv. When
  this becomes a card, that is the guidance the three publishers should carry.
- The `## Finding decisions` heading location is now checked, not merely stated: `_parse_decisions`
  refuses the section outright in any artifact outside `docs/audits/`, names the offending path, and
  leaves the finding open. Measured before the fix: an identical table under `docs/impl-guides/`
  closed its finding and `check` exited 0, byte-for-byte the same as the correct location — the
  location read as enforced and was not.
- The orchestrating session's own effort is a live value the operator states, never read from
  `~/.claude/settings.json` or its equivalents — the measured case this round read `high` there
  while the session was running at `max`. Where the launch call carries no effort parameter, that
  live value becomes every launched agent's effort; a coordinate the call cannot carry at all stays
  missing and recorded, and never licenses substituting a different model to restore an on-table
  pair.
- Moving the repository leaves installed symlinks dangling; rerun `./install.sh` — it replaces
  dangling links regardless of origin and still refuses foreign links that resolve.
- `install.sh` is idempotent and does not replace foreign same-named links that resolve.
- `check` defaults `--base` to `HEAD` inside a Git work tree, so a bare run enforces the immutability
  and Handoff guards instead of printing a hollow `ok`. There are **three** outcomes, not two.
  Outside a work tree, or before the first commit, it warns on stderr and still exits 0. A *wedged*
  git is the third case and is an error, never "no HEAD": `_default_base` returns `(base, errors)`
  and a `_git` timeout string travels in that list, so a bare `check` prints
  `ERROR: git rev-parse timed out (60s)` and exits 1. Folding the timeout into the warn path is what
  let a fully wedged git print `ok` and exit 0 with every Git-backed guard silently skipped. `open`
  never defaults a base — it stays a pure derivation, because the documented `open` flows run
  against in-progress drafts.
- Git status and diff paths are read as `-z` NUL records. Reverting to line splitting silently
  reintroduces bogus keys for renames and for any path with a space or non-ASCII character — a
  Polish report filename was the measured case, and the miss is silent, not an error.
- A worktree makes a healthy repo look broken: checkouts with `core.symlinks=false` materialize every
  `{skill}/references` symlink as a 13-byte text file, so the symlink contract test fails 18 times.
  Run that check in the main tree; never "repair" the links from inside a worktree. This is also
  why implementation rounds here run in a shared working directory, not isolated worktrees.
- Every non-test `.js` on disk under `design-prototype/` needs a floor entry in
  `executable-quality-baseline.json` — the coverage checker fails `INVENTORY_UNFLOORED` otherwise.
  The only exclusions are one named list in `check-node-coverage.js` (config, `node_modules/`,
  `test/**`), matched at any depth so the same three entries cover `tools/` and `templates/`
  alike. The root is the exported `INVENTORY_ROOT`; import it rather than recomputing a root
  locally, which is how `run-node-coverage.js` silently narrowed the sweep back to `tools/`
  after IMPL-19 widened it.
- `ruff`'s `extend-exclude` anchors with `./`, not with a leading `/`. A bare `docs` matches any
  directory of that name at any depth; `"/docs"` matches nothing at all and silently un-excludes
  the root, which is the failure mode — the sweep jumps from 97 to 401 files and the immutable
  `docs/` corpus enters the format gate. `"./docs"` is the form that anchors.
- A rule about what a **report says** needs an assertion that opens a report.
  `NamedModelInReportsTests` in `tests/test_report_content_contract.py` is the shape to copy: derive
  the subject set from `tracked_markdown_records()` (narrowed by report-role name shape *and* by
  carrying a real field bullet), exclude the pre-rule corpus by deriving ancestry against
  `TIER_RULE_COMMIT` rather than by listing paths — those reports are immutable, so an ungated sweep
  deadlocks with no legal repair — and make any already-committed waiver **self-invalidating**, so
  it fails the day its row becomes compliant. `POST_RULE_REPORT_FLOOR`, `POST_RULE_TIER_ROW_FLOOR`
  and `PRE_RULE_REPORT_FLOOR` are floors, not equalities, because the post-rule set grows every
  round; what a floor still catches is a parser that quietly stops matching. Four ways to defang
  this silently, all closed and all worth remembering: lower a floor, empty the exception dict, move
  the boundary commit (`PROBE-B1`/`-B2`/`-B3` are the recorded reverts), or leave a waiver prefix
  unconstrained — `"row": ""` satisfies `startswith` for every row, so `row` is now asserted
  non-blank and a prefix of exactly one row, checked over all rows.
- `latest-changes-review` skips context-only commits and reviews the current diff.
- Review → plan → implementation → verification is user-driven; skills do not auto-invoke one another.
  `review-cycle` is the skill whose entire job is that sequence, and it holds the boundary by
  emitting a goal-loop plan the *harness* executes — it invokes no skill itself. That is what keeps
  this line true with a cycle orchestrator installed, not an exception to it.
- A missing finding in a later review is not evidence of resolution.
- A quick review with actionable findings must save them; clean quick reviews stay chat-only.
- `### IMPL-nn:` with a colon creates card identity, so only a guide may use it. A report that
  discusses a card writes `### IMPL-nn — …`; the colon form made the documented `impl-verify`
  template fail the check that same skill mandates. The template test now pins this both ways.
- A downgrade is `failed`, `partial`, or `blocked` and needs an `IV-nn` row that names the
  downgraded card in a cell that *is* that ref or ID by itself — any column, never a sentence
  containing it — on a row whose own ID carries the `IV-` prefix; the guard checks coverage per
  card, so an unrelated finding row does not lift it, and prose inside `## Findings` creates no
  identity and never counts. `not checked` is an abstention, not a contradiction, and is
  deliberately outside the rule.
- The skill payload budget caps one file; `tests/test_skill_behaviour.py` caps what one invocation
  actually costs. `conversion-review` passes the 30 KB per-file target and still reads ~100 KB per
  run through its area files — the per-invocation ceiling is the gate that sees that.
- **A contract test that pins a count forbids the next legitimate addition, and a guard that derives
  its subject set must not pin a literal that derivation can outgrow.** Two measured cases, one
  round, both in tests written by careful agents. `template-contract.test.js` asserted
  `comments.html` loads exactly **1** `<script src=`, meaning "no second backend client"; the moment
  that page legitimately mounted the discussion module the rule failed for a reason it was never
  about. It now derives *which* script defines the layer and requires every other one to stand up no
  client — strictly stronger, and open to a third module. In the same round a guard that derived its
  pages from the templates calling `protoDiscussion.mount(` pinned the prose phrase
  `both pages are regenerated`; its own derivation then found a third page and the literal became
  false. Pin the rule and its cause, never the tally. The tell is a number or a plural in an
  assertion whose subject set is computed.
- **An agent that runs only the gates its card names misses the ones it broke.** Measured twice in
  one round: a card scoped to `design-prototype/templates/` reddened three Python contract tests and
  reported `blocked: none`, because it ran only the Node block; a card scoped to Python reddened a
  Node contract test, because the Node suite reads `design-prototype/SKILL.md`. The two suites read
  each other's files. An orchestrator gating a round with one language's block will commit the other
  language's breakage — which is what happened here at a round boundary, and cost a whole extra
  integration pass to find.
- **Derive a regression guard from the invariant, not from the files that happen to be correct when
  you write it.** Seven adversarial verifications have now found a fix whose guard could not fail,
  and every one was silent — reverting the fix left the suite green. Only the revert probe settles
  it. The shapes, each measured here at least once:
  1. **An untested half of a two-sided fix.** Probe both directions; neither may redden the other's
     test.
  2. **A sweep listing only already-clean files** — no subject can fail.
  3. **A fixture merely *shaped* like the failure.** An anchored `^…$` makes a list item, an
     indented line or a backticked mention a non-match. Check the fixture against the pattern.
  4. **The same, relocated into a constant.** A guard that iterates `MEASURED_CASES` reports nothing
     when the dict is emptied. So a guard iterating a constant must also assert that constant
     against something derived from the artifact, both ways — trimming an entry fails, adding one
     without its recorded case fails. Probe the constants, not just the files.
  5. **A vacuous *probe*** — one level up. `PROBE-7A`'s "new" payload was byte-identical to HEAD, so
     it was green before and after and exercised neither rule. Check the payload against the
     artifact; `tools/probe_runner.py` refuses an inert one before measuring.
  6. **Text that ships with no guard at all**, the weakest shape and the easiest to miss because
     there is nothing to probe. An addition to a `SKILL.md` or a shared reference gets a contract
     assertion in the same card, or the card records why it needs none. A probe predicting an empty
     set declares `green_control` and says what staying green demonstrates.
  7. **A guard that only fires on one platform.** The NFD reach test depended on
     `core.precomposeunicode`, a macOS-only Git option, so CI ran it without exercising the route.
  Two rules cut across all seven. Record the reddened **set difference**, never a raw total — a
  probe filed as "37 tests" against a tree with 4 unrelated reds re-runs at 33 and cannot be
  reproduced from the artifact. And the probe belongs to whoever **integrates** the round, not to
  whoever writes the fixture: these shipped because the bullet was checked off by the author instead
  of executed. A probe's blast radius may legitimately exceed one test — reverting `doctor.sh`'s two
  `frontmatter_block | grep` call sites reddens two, one guard expressed twice, not a count to relax.
- The context budget's binding family is `review`, not `design`. `design-prototype` never names
  `references/review-lifecycle.md` on its mandatory path, so growing the lifecycle contract cannot
  move `design` at all — its own headroom is irrelevant to that file, whatever figure it currently
  carries. Size an addition to `review-lifecycle.md` against `review`'s LIVE headroom, computed with
  `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes, load_fixture;b=load_fixture('context-budget.json')['families']['review'];print(b['ceiling_bytes']-invocation_bytes('extended-code-review'))"`
  — the tightest of the four families the file actually reaches. The 1741 guide's own edge case
  named `design` here and was wrong; measure with `invocation_bytes()` rather than trusting a
  recorded rationale — this gotcha included, which is why no byte figure is inlined here any more.
- The routing sweep thresholds on a **ratio** to the winner, so a new skill's description can push
  unrelated skills over 0.5 without any of their scores changing. A description that legitimately
  reuses one real token doubles that token's document frequency, halving every contribution from
  it; when the token was carrying the top scorer, the winner collapses and every runner-up's ratio
  rises on arithmetic alone. `outcome-review` keeping "fix" compressed the delivery roadmap brief
  from 1.0 to 0.567 and pulled four score-unchanged skills over threshold. The fix is a named
  `allowances` entry per skill, never a threshold change — and check whether a new claim is a real
  overlap or just this compression before rewording anything.
- A documented template that self-references its own report path needs a `TEMPLATE_SUBSTITUTIONS`
  entry in `tests/test_lightweight_contract.py`, or `DocumentedTemplateTests` materializes it to a
  fixed fixture path and every row reads as an effect claimed for another report's finding. The
  template must also carry one `## Expected effects` row per documented finding — `impl-verify`
  shipped three findings against one row and taught exactly the half-filled table the check exists
  to catch.
- Never hardcode the vault's session-contract version. `doctor.sh` reads the contract and cutover
  from `AI/Sessions/__manifest.md`; a vault ahead of this repository warns and skips rather than
  failing, and pre-cutover notes are never validated against a contract written after them.
- `finding_guard` ignores fenced and indented code blocks — quoted lifecycle tables create no
  identity. **This repository owns no rule about what a fence is, and that absence is the point.**
  `_read_markdown` runs markdown-it-py's block pipeline and takes the quoted set from every `fence`
  and `code_block` token's `map`; the line array comes from the parser too, so the seven extra break
  characters `str.splitlines()` recognises never enter the model. Four cycles and seven findings
  preceded this, each replacing one rule of ours with a better rule of ours — the last bound a
  closer to its **opener** where CommonMark binds it to its **containing block**, which no local
  rule can fix, because the missing piece is a container model. So an eighth fence finding does not
  mean "patch again": no rule of ours about fence *structure* survives, and it is either an oracle
  bug or a finding about how the guard *uses* the parsed result. **That prediction was tested within
  the hour and both halves landed as the second kind** — `_visible_lines` rebuilding the retired
  line model from a caller's pre-split list, and `QUOTED_BLOCKS` being an allowlist of two while
  CommonMark also renders `html_block` unparsed. Selecting which token types count as quoted is
  still a rule of ours; it is now three entries and asserted against the renderer for `<!-- -->`,
  `<pre>`, `<script>`, `<style>` and `<textarea>`. Read "closed by construction" as scoped to fence
  syntax, never to the whole question of what a reader is shown. The dependency is deliberate and has no
  fallback — two parsing paths would be two behaviours — and it is a **runtime** dependency, not a
  dev extra: a `python3` without it fails every documented gate on its first line. `install.sh`
  warns when the interpreter it finds cannot import it, and README's install block says to install
  it, because before this round "clone and run install.sh" was a complete install and now it is not.
- **A probe's command must be executable as written, and "it failed" is not evidence that it
  measured anything.** The runner now refuses a non-measurement on both sides —
  `baseline-uncollected:` when the run before the mutation never reached the tests,
  `probed-uncollected:` when the mutation is what collapsed it. Measured: five probes spelled
  `python3 -m unittest …` against an interpreter lacking `markdown_it`, so both runs reported one
  synthetic import failure, the difference was empty, and five non-measurements printed as
  `mismatch`. The probed half is the worse one and the half a reproduction-derived fix misses: only
  that side collapses, so the difference is non-empty and names `unittest.loader._FailedTest` as
  though it were an assertion. **The refusal only recognises how `unittest` announces a collapse** —
  a Node probe is still on you, and `node --test test/refresh/` (the directory form) dies with
  `MODULE_NOT_FOUND` identically with and without the mutation. Its correct verdict is `refused`.
  A Node probe cannot be validated by the runner at all, since predicted names must resolve under
  `tests/`; measure it by hand, check the baseline run first, and never hand-roll a driver — one
  reading `✖ test/refresh` as a *test name* reports a confident mismatch about its own parsing.
- **Trimming and re-flooring are not interchangeable, and the fixture ranks them.** `on_failure`
  puts "move detail off the mandatory path" ahead of "record a new ceiling", and one round produced
  both answers within an hour. An integrator's 670 B explanatory paragraph on
  `references/review-lifecycle.md` breached `memory` and was cut to 141 B — prose that could shrink
  without losing a rule. `IMPL-9`'s +344 B on `references/untrusted-content.md` breached the same
  family and the ceiling moved instead — that text *is* the capability the card exists to add, on
  the one file all 20 skills read. Ask which of the two you have before reaching for either.
  Watch the per-file target separately from the family ceiling: `vault-review/SKILL.md` sits at
  29,947 B against the 30,000 B target with no `TARGET_EXEMPTIONS` entry, so the next editorial line
  in that file fails `tools/skill_payload_budget.py` outright.
- The npm-audit policy CLI tests use a temp empty-policy fixture, never the live
  `npm-audit-policy.json` — a real reviewed exception is UNMATCHED against fixture audits, so
  coupling the tests to the live file reddens the suite exactly when the policy is doing its job.
- A revert probe whose target sits on a **mandatory invocation path** also reddens
  `test_the_recorded_family_maximum_matches_a_live_remeasure`, because that test compares
  `invocation_bytes()` against the recorded fixture byte-exactly and the probe's own mutation moves
  the bytes. A prediction naming only the guard under test is therefore *incomplete*, and the runner
  reports it as a `mismatch` — measured: `PROBE-B2` reverting `references/review-lifecycle.md`
  predicted one test and reddened two. Two ways out, and the second is better: include the budget
  test in the predicted set, or **scope the probe's command** to the module that carries the guard,
  which is what the same round's `ran=68` and `ran=20` probes did and why they matched. The guard
  itself was proven either way; only the prediction was wrong.
- `tools/probe_runner.py` resolves predicted test names **only under `tests/`** — it is
  Python/unittest-only. A Node-side card's probe is `refused` with `predicted-test-unknown`, and the
  refusal is correct rather than a bug to route around: do not fabricate a Python test name to get
  the spec accepted. Measure it by hand instead — snapshot, apply the byte-exact payload, run the
  Node command, record the reddened set, restore, and `cmp` the restore — and say in the report that
  the runner could not validate it. Both `design-prototype` cards in the v11 round were measured
  that way and matched.
- The quality-gate block is mirrored in **three** files — `CLAUDE.md`, `AGENTS.md` and `README.md` —
  and `test_quality_gate_blocks_agree` requires them byte-identical. Changing a coverage floor in
  one is a red suite, not a doc nit; `.github/workflows/tests.yml` is the fourth copy and
  `test_ci_runs_the_coverage_commands_the_docs_publish` ties it to the other three.
- A CLI exercised **only through a real subprocess is invisible to coverage**, so it scores as dead
  code while being fully tested. `tools/probe_runner.py` grew a CLI and kept only the subprocess
  harness, and `main()`/`report()` read as uncovered — which is what pushed `tools/*` from 83% to
  77% and breached the floor after the round added code. The fix is the second harness, not a lower
  floor: an in-process runner that patches `sys.argv` and redirects stdout/stderr, exactly the shape
  `run_guard_in_process` already has for the guard. Both shapes stay — the subprocess tests prove
  the shipped entry point runs, the in-process ones prove what it returns and prints.
- `git merge-base origin/main HEAD` is **not** a safe universal CI base: on a push to `main` the
  remote-tracking ref already equals `HEAD`, so the base resolves to `HEAD`, the diff is empty, and
  every Git-backed guard has no subject. Keep `github.event.before` as the push path and use
  merge-base only for the cases where `before` is unavailable (branch creation's all-zero SHA, a
  force-push, `workflow_dispatch`). A base that does equal `HEAD` is announced with a `::notice::`
  rather than passing silently — an unannounced empty range is indistinguishable from a guard that
  ran and found nothing.
