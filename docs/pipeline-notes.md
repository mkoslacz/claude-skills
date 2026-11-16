# Pipeline notes

On-demand overflow for repository-specific operational detail. The active workflow is
defined by `CLAUDE.md` and `references/review-lifecycle.md`; write new material here only
when it would exceed the curation budget of `CLAUDE.md`.

The retired persisted review graph, its export and its archive were removed from the
checkout. They remain recoverable from Git history.

## Operational gotchas

- The delegated pipeline, per-card report readings and reservation amendments have one detailed
  owner each: `references/implementation-report-authorship.md`,
  `references/report-draft-preflight.md`, and `references/execution-cost-controls.md`. Keep these
  procedures there; this file is the operational gotcha index.

- A verdict or finding table a skill writes into a target project's `docs/audits/` either mints a
  permanently open finding with a Handoff or is an INACTIVE artifact without one; write claim
  verdicts under `docs/context/` instead. [OP-04]
- Long chained report names exhaust filesystem component limits; after several re-plans start from
  a short `operator-findings` report and guard the longest component.
- Under PEP 668, use a dedicated venv with `markdown-it-py` rather than global pip or
  `--break-system-packages`.
- `## Finding decisions` belongs only in `docs/audits/`; the parser refuses it elsewhere.
- Moving the repository leaves installed symlinks dangling; rerun `./install.sh` — it replaces
  dangling links regardless of origin and still refuses foreign links that resolve.
- `install.sh` is idempotent and does not replace foreign same-named links that resolve.
- In a Git worktree `check` defaults to `HEAD`; outside Git it warns, while a Git timeout is an
  error. `open` stays a base-free derivation.
- Git status and diff paths are read as `-z` NUL records. Reverting to line splitting silently
  reintroduces bogus keys for renames and for any path with a space or non-ASCII character — a
  Polish report filename was the measured case, and the miss is silent, not an error.
- Materialize tracked symlinks in managed worktrees with per-command `git -c core.symlinks=true`;
  never change shared Git config or use `core.symlinks=false` as a reason to retain clone ownership.
- Every non-test `.js` on disk under `design-prototype/` needs a floor entry in
  `executable-quality-baseline.json` — the coverage checker fails `INVENTORY_UNFLOORED` otherwise.
  The only exclusions are one named list in `check-node-coverage.js` (config, `node_modules/`,
  `test/**`), matched at any depth so the same three entries cover `tools/` and `templates/`
  alike. The root is the exported `INVENTORY_ROOT`; import it rather than recomputing a root
  locally, which is how `run-node-coverage.js` silently narrowed the sweep back to `tools/`
  after IMPL-19 widened it.
- Comment message writes use Firestore server time, not client ISO strings: browser and Admin
  writers must use `serverTimestamp()`, and emulator fixtures that create a message must update
  the parent thread's `updatedAt` in the same batch. The rules compare both fields to
  `request.time`; a standalone message fixture is therefore expected to fail.
- The Python contract gate derives the exact `optional-dependencies.dev` pins and reports host
  drift as `DEV_DEPENDENCY_MISMATCH` (or skips with `DEV_DEPENDENCY_MISSING`). Run it in the
  project's pinned venv rather than treating a green system package set as evidence.
- Ruff's root docs exclusion is `./docs`, not `/docs`.
- **An expected-effect observable must never be pinned to an absolute line range in a file the fix
  will edit.** Measured as `EFF-02` of the 2146 review: three rows used `sed -n <start>,<end>p` into
  `references/scratch_workspace.py`, the round's own edits moved the code, and two of the three then
  returned a value *byte-identical to the one recorded at emission* — while watching unrelated lines.
  That is a false negative indistinguishable from "the fix never landed", and `outcome-review` is
  where it surfaces, one round too late. Anchor on a symbol, a derived count, or an executable
  behaviour. The same round produced three other inadmissible shapes worth recognising: an observable
  reading a host property no repository change can move, one pinning a single spelling of a call
  rather than the behaviour, and one reading the very object its own recommendation forbids changing.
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
- Skills normally hand off rather than invoke one another, and exactly two exceptions exist.
  `review-cycle` is the sole bounded orchestrator: a target plus checkable outcomes defaults to
  `run`, invokes the planning/delivery/verification/outcome steps, and needs no second prompt; explicit `plan-only` builds the complete
  guide/Goal package and stops before `/start-impl`. Conversational `/impl-guide` and `review-cycle`
  `capability`/`direct-change` must first clear
  `references/operator-intake-research.md`; one English `OP-nn` report follows only after its
  material gates clear. `capability` needs reference evidence; `direct-change` does not. A
  `delivery_round` is an admitted `/start-impl` → fresh independent `/impl-verify`, never a guide,
  wave, phase, outcome, or `O(n)` observation; the phase machine enforces the plan-selected bound
  (default five attempts).
  The second exception orchestrates nothing: `session-wrap-up`'s Phase 3d calls `session-learnings`
  once, **terminally and unlooped**, when that skill is installed, and skips silently when it is
  not. It starts no cycle, drives no loop and returns to its own finalize step, which is why it
  needs no bound — a skill that can invoke a second time is an orchestrator and owes one.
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
- Derive a contract guard's subject set and assert the invariant, never a literal count or a
  plural that the derived set can outgrow. A number in an assertion over computed subjects is a
  regression smell.
- **An agent that runs only the gates its card names misses the ones it broke.** Measured twice in
  one round: a card scoped to `design-prototype/templates/` reddened three Python contract tests and
  reported `blocked: none`, because it ran only the Node block; a card scoped to Python reddened a
  Node contract test, because the Node suite reads `design-prototype/SKILL.md`. The two suites read
  each other's files. An orchestrator gating a round with one language's block will commit the other
  language's breakage — which is what happened here at a round boundary, and cost a whole extra
  integration pass to find.
- Derive a regression guard from the invariant, then prove it with a non-inert revert probe:
  test both halves of a two-sided change; assert constants against the artifact; validate the
  fixture and payload; record the reddened **set difference**, not a raw count. The integrator,
  not the author, executes the probe.
- **A mandatory-path file's binding context-budget family is live-derived.** Pass the file being
  grown as the final argument; the command derives reached families from `invocation_files()` and
  their current maxima from `invocation_bytes()`, with no family or skill selected in advance:
  `python3 -c "import pathlib,sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files,invocation_bytes,load_fixture;t=pathlib.Path(sys.argv[1]).resolve();f=load_fixture('families.json')['families'];b=load_fixture('context-budget.json')['families'];print(sorted((b[n]['ceiling_bytes']-max(invocation_bytes(s) for s in p['skills'] if t in invocation_files(s)),n) for n,p in f.items() if any(t in invocation_files(s) for s in p['skills']))[0])" references/review-lifecycle.md`
  Change only the final path for another file; re-run after every mandatory-path edit instead of
  trusting a recorded winner or rationale.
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
- Each prospective `impl-verify` IV `Read how` is self-contained: an exact command or named
  manual reader, plus the fresh fixture/root setup when needed. Its live-template contract is
  `ImplVerifyExpectedEffectReadHowContractTests`; never rewrite a committed historical report to
  manufacture that evidence.
- Never hardcode the vault's session-contract version. `doctor.sh` reads the contract and cutover
  from `AI/Sessions/__manifest.md`; a vault ahead of this repository warns and skips rather than
  failing, and pre-cutover notes are never validated against a contract written after them.
- `finding_guard` takes quoted regions only from markdown-it-py's CommonMark block tokens; it owns
  no fence grammar and has no fallback parser. Treat fence-shaped regressions as parser-oracle or
  consumer issues, then test the selected token types against the renderer.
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
- **Trimming is the only failure branch left; re-flooring was deleted.** `on_failure` used to rank
  "move detail off the mandatory path" ahead of "record a new ceiling", and one round produced both
  answers within an hour. The second branch is gone: a ceiling is now an ordinary pinned constant,
  the equality that derived it from the measurement it bounds is deleted, and raising one is an
  operator gate. The history below is why the branch existed and why it went. An integrator's 670 B explanatory paragraph on
  `references/review-lifecycle.md` breached `memory` and was cut to 141 B — prose that could shrink
  without losing a rule. `IMPL-9`'s +344 B on `references/untrusted-content.md` breached the same
  family and the ceiling moved instead — that text *is* the capability the card exists to add, on
  the one file all 29 skills read. Ask which of the two you have before reaching for either.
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
  and `test_every_documented_gate_block_copy_is_identical` requires them byte-identical. Changing a
  coverage floor in one is a red suite, not a doc nit; `.github/workflows/tests.yml` is the fourth
  copy and `test_ci_runs_the_coverage_commands_the_docs_publish` ties it to the other three.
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
- **Node 22 is mandatory for the full Python and native-coverage gates.** Node 26 changes the
  `node --test` reporter contract; select `node@22` on PATH before either suite.
- Use the configured Python venv for `ruff`, `mypy`, `coverage`, `markdown-it-py` and `PyYAML`;
  Homebrew Python is externally managed and missing `yaml` surfaces as import-test failures.
  **Nothing checks that the running toolchain is the pinned one** — CI installs `[dev]`'s exact pins
  while a drifted local `ruff` formats differently, so local green and CI green are not the same
  measurement (`docs/audits/code-review-report-v15.md#CR-05`).
- **A harness-isolated agent worktree is cut from `origin/main`, never from local `HEAD`.** Git's
  own reflog says `branch: Created from origin/main`. Since `git push` is excluded from every
  allowlist tier, local `main` ahead of the remote is this repository's normal state — so every
  harness-isolated launch starts stale by default, and a guide committed this session does not exist
  on the agent's disk at all. Stale launches burned six agents and 468,184 tokens here — the third
  recorded instance, after 2026-08-02 and 2026-08-17's 547,175. The repair is provisioning, never
  recovery: `wave_driver.py prepare` gives each native Claude writer its own worktree at the exact
  launch base and launches it without harness isolation, as the delegated route already does. A
  writer whose HEAD is not the expected base — a clean ancestor included — stops and reports
  `blocked`; it never runs `git merge --ff-only` or any other recovery command
  (`references/runtime-execution.md` → `## Isolated workspace`).
- **Admission is a launched-agent boundary.** `impl-verify` must run through a freshly launched
  sub-agent with explicit accepted model and effort selectors; an inline top-level session has no
  launch receipt. Read the runtime-specific JSONL record map for those coordinates and writer
  terminal facts, name one missing coordinate in a blocked report, and land no commit between the
  last writer terminal event and admission. The pre-boundary blocked report remains immutable by
  ancestry-derived subject selection. The Codex `economy` row remains a tier and uses runtime-neutral
  strongest-accepted-effort wording; the Claude cell and `standard` row stay byte-unchanged.
- **A report saying no revert probe was specified still trips the probe-claim detector**, which
  matches the phrase wherever it appears — including in a sentence measuring that none exist and in
  a quoted `grep` for the heading. Write an **empty** `## Probe results` table carrying the seven
  mandated columns. That is also the better artifact: an omitted section and a section nobody wrote
  read identically, and those are the two states a reader must be able to tell apart. Cost three
  separate fixes in one session before being written down.
- **Every `## Card results` row needs the full guide path in its ref.** Abbreviating it with an
  ellipsis makes the guard read the row as recording no outcome, so a report that looks complete
  registers nothing. Same for `Handoff Scope` in a *source* report, which takes bare IDs instead —
  the two shapes are opposite and both are checked.
- **`$?` after a pipe is the exit code of the last pipeline element, not the command you care
  about.** `ruff format --check . | tail -1` reported a red gate as green here. Redirect to a file
  and read the exit code from it — and note this is the same rule the skills now state for reading
  test output, for the same reason. **The obvious workaround is shell-specific and fails silently
  in this repository's shell:** `${PIPESTATUS[0]}` is bash's spelling, and zsh's array is
  1-indexed, so in zsh index `0` expands to the empty string and `EXIT=${PIPESTATUS[0]}` records
  no exit code at all while looking like it did. Measured here on a `git push`. Use
  `${pipestatus[1]}` under zsh, or avoid the pipe and read `$?` directly — and when a command's
  result matters, confirm it with an independent measurement rather than a captured variable.
- **Run the quality-gate block as `CLAUDE.md` currently spells it, never from memory.** The
  block's first command changed from `python3 -m coverage run --branch -m unittest discover -s
  tests -t .` to `python3 tools/concurrent_test_run.py`, and the four `coverage report
  --fail-under` commands below it read the dataset that runner combines. Running the old line
  still executes the suite, so every exit code reads `0` and nothing announces that the published
  gate was not the gate that ran. Measured at the 11.0.0 release: the block was started from
  recall, and only a diff of the documented block against `v10.0.0` caught it. `sed -n '/^##
  Quality gates/,/^```$/p' CLAUDE.md` is the cheap check.
- **A defect repaired by an action that produces no commit has no closure word.** `rejected` says
  the work was declined; `landed` demands a `Delivery commit` the checker resolves; `discharged`
  demands the finding be planned by an active guide. A reclamation, a `./install.sh`, or a host
  setting fits none of them. Two such cases in one session. Naming an unrelated commit to fill the
  cell is exactly what that contract exists to prevent — leave the finding open and say why.
- **Two cycles bundled into one release pin each closing outcome at its own cycle's head.**
  `launch-outcome` refuses a lifecycle gap that holds another cycle's code commit
  (`WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths`). Measured in 16.12.13: v83's
  outcome refused at the pre-release head 8f4acd08 because v84's IMPL-1 sat in its gap, and
  launched at v83's own `O(2)` commit 207f4d94; v84's launched at its `O(1)` 8f4acd08. Both commit
  after the release commit, the earlier cycle first.
- **A decision-closed target ref needs a later ledger observation before launch.** When a committed
  decision closes a target ref after `O(n)`, `resume` admits no closing outcome until an observation
  omits the ref, so `launch-outcome` at a `--head` before that observation refuses. The coordinator
  commits `O(n+1)` with `round_close.py observe` and passes its full SHA as `--observation <commit>`;
  that commit must descend from `--head` and its ledger history must hold the `O(n+1)` row. A launch
  at a `--head` that holds `O(n+1)` needs no flag. 16.12.14 paid two closing-outcome reruns for
  this ordering (v90 `CR-01`).
- **`evidence_retention.py close --resume` takes the closing `resume` JSON output, not the run's
  `RESUME.md`** (the Markdown log fails with `unreadable resume record: Expecting value`). Move the
  frozen Asystent clone (`ASYSTENT_REPRO_ROOT`) into the next run before closing the old one.

## Shared AI memory

The scoped baseline and eight open root-cause findings are in
[`docs/audits/vault-review-report-v1.md`](audits/vault-review-report-v1.md). The critical trust
boundary is that a structurally valid session receipt is not implementation or verification proof
until its repository-local provenance resolves. Resolve user scope before loading `vault-review`'s
full-vault/OpenClaw path; `AI/Sessions/` is written by Codex and Claude through `brain-memory`,
`session-wrap-up`, and setup/hooks, while `memory-curate` owns only the derived index.
