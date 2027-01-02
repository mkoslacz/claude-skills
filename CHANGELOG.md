# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [16.19.1] - 2027-01-02

Six repairs from a trial of a full cycle. Every check stays, and the fence has not changed.

### Fixed
- **`round_close.py observe` names its files the way the commit check takes them.** It printed absolute paths, and `lifecycle_gate_dispatch.py --path` takes only paths relative to the repository. `snapshot` and both registers are now relative to `--root`. `--previous` accepts that same value from any folder, and an absolute path still works. A script that opens the printed `snapshot` itself must now join it to the repository root.
- **A gate snapshot no longer refuses a writer that finished in the same second.** `protected_gate_evidence.py snapshot` waits for the next second, at most one, and then reads the checkout again. Comparing whole seconds would only have moved the refusal behind the full gate. A writer with a time in the future is still refused.
- **A repair wave no longer lists the same file twice.** When the corrected reader was already among the agent's files, `wave_driver.py prepare` added it again and then refused its own list with `duplicate owned path`. A path the plan itself repeats is still refused.
- **`round_evidence.py gap --output` works with a name without an extension.** The temporary clone took the same name as the result, so the command ended with `Operation not permitted`.
- **The verifier gets the command that reads the gate evidence.** In four verifications of four, the first attempt was refused, three times because some program names were missing. The launch context now holds one command for each gate with all recorded names, as `protected_execution.gate_evidence_read`. The verifier still enters the published gate command itself and checks the names, so a gate that ran something else is refused as before.
- **Probes that start with `xcrun swift test` run.** They were refused with `swift-tool-write-refused` for two reasons. Plumbrule added `--no-cache`, which makes `xcrun` write its cache, and the cache was filled for the user's home folder while a probe has its own. Plumbrule no longer adds the option and fills the cache for the probe's home. A real write refusal still refuses the probe, and so does a cache that could not be filled.

### Known and still open
- `xcrun xcodebuild test` no longer stops at the `xcrun` cache, but on a Swift package `xcodebuild` itself still cannot write its package files inside the fence, so the probe collects no test. `swift test` and `xcrun swift test` work.

## [16.19.0] - 2027-01-01

Mutation probes of Swift packages take a quarter less time. The code is still built from nothing for every probe, and the fence has not changed.

### Changed
- **Swift probes read the computer's `xcrun` cache.** Every `swift test` asks Apple's `xcrun` for a few tool paths, and a probe had to compute each answer again, 1.5 to 4.8 seconds at a time. Now `run-probes` asks the same 15 questions once, outside the fence, before the first probe, and the probes only read the answers. This takes about 6 seconds on an empty cache and 0.1 seconds on a full one. The first verification of a trial repository, 131 probes in 42 calls, took 85 minutes instead of 113 with the same result for every probe. When the cache cannot be filled, the probes run at the old speed and nothing is refused. Repositories without Swift never start `xcrun`.

### Added
- **`PLUMBRULE_WRITER_CHECKS_DIR`** moves the records of the writers' checks out of `/tmp`, for repositories that forbid it. It must name an absolute folder that the writer's sandbox can write. Records that already exist in the old folder are still read. Without the variable nothing changes.

### Known and still open
- One test of the trial repository is unstable on a busy computer, with the old version as with this one. Of eight runs with a mutation it should notice, it missed 2 and 6 in two measurements of the old version and 3 in one of this version. On a quiet computer it noticed every one. A probe whose test behaves like this needs a second look, not a conclusion that the test is missing.
- A probe whose command starts with `xcrun swift test` is refused with `swift-tool-write-refused`, as before. `swift test` works.

## [16.18.1] - 2027-01-01

One repair. It blocked a running cycle.

### Fixed
- **Lifting a gate was counted as a stall.** A cycle that an operator gate stopped before its first wave could not go on: the row of the gate and the row that lifted it counted as two attempts without progress, so `observe` wrote `stall` and `resume` admitted no work. The stall now counts completed delivery rounds after which nothing left the open set, each round once. A gate, the row that lifts it, a round still running and a second observation of the same round do not count. Two rounds of work without progress stop a cycle as before. `observe`, `resume` and the launch checks read this one rule.

### Known and still open
- A false `stall` that an older version already wrote into a ledger stays in force. The operator lifts it as any other stall.

## [16.18.0] - 2027-01-01

One change after two trials that stopped near the end: the operator can agree to a smaller repair before the work starts.

### Added
- **A smaller repair agreed before the first wave.** Two trials ended waiting for a word that could have been given at the start: a finished card stayed `partial`, or the closing review raised the part that was left out on purpose. A `narrowed` row in a decision report now names the finding, quotes the operator's own words with their date, and says what will be done and what stays. It closes nothing. The card still needs its verification, and the verifier and the closing review judge it by what was agreed. What stays is listed as a known limitation, and one row brings it back as open work, which only a newer plan can then close. A row without the quote or the date is refused, and neither an agent nor a supervising session may write it for the operator (`references/review-lifecycle.md`).

### Changed
- **The planner asks for the operator's decisions together, before the first wave.** Each question says what would be done, what would stay and what the planner recommends. The other cards start without waiting.

### Removed
- For a finding the operator narrowed, the report check no longer holds a verified card to the finding's original count. It still requires that the count rises when another case is planted.

### Unchanged
- Older cycles read as before: 96 cycles of this repository, 34 states of a second one, 43 commits of a third and 25 of a fourth give the same result as in 16.17.1.

### Known and still open
- The tool checks that a quote and a date are there, not who said the words or whether they mean yes.
- A row may also be added after the work started. Nothing refuses it, and a card that was already judged keeps its verdict until it is verified again.

## [16.17.1] - 2027-01-01

Six repairs after a trial on a Swift repository. No new step and no new required document.

### Fixed
- **A small repair with a test was refused in Swift, Java and C# repositories.** Only lower-case test names were known, so `ScannerTests.swift` counted as a third product file. Such files and folders now count as tests, and a refusal lists which files it counted as product and which as tests. Repairs the old count accepted still pass.
- **The fresh check after a repaired finding did not start.** The instructions promised it, but `launch-verify` refused the repair's commits as undeclared changes. It now takes them without extra flags, and the verifier judges those commits instead of the whole round, as it already did for a repaired card. A repair made before a new attempt's first check no longer narrows that check.
- **`--commit-index` committed a document that the check had just rejected.** A committed document cannot be corrected, so one bad row could stop a whole cycle. The command now runs the same check first and refuses. Only an error that the staged documents bring stops the commit: older errors, files beside the index and documents that a merge brings from its other side do not.
- **The operator's limits never reached the agents.** What was forbidden for a run, such as scanning a disk or opening windows, stayed in the order. Write it into `.plumbrule/limits.md` of the repository: writers, the report's author, the verifier, the closing review, the second model and the triage agent now get it word for word. `triage-run.sh` also takes `--limits <file>`. Without the file nothing changes.
- **The fence around the triage agent and the second model left the system volumes open.** An agent could list the names of hundreds of thousands of real files there. `/System/Volumes` is now closed.
- **One report held 790 KB of evidence on a single line.** Saved runs and documents under `docs/` are now a count and a checksum instead of a list, and each listed file has its own line. The same record takes 195 KB. Older reports are read and checked as before.
- **Two messages gave poor advice.** A refused comment decision now names the field, the line and the length it expects. A stray file in the checkout is first to be removed or moved away, not committed.

### Unchanged
- Older cycles and reports read as before: 96 cycles of this repository, 34 states of a second one and 36 commits of a third give the same result as in 16.17.0.

### Known and still open
- Finish a running verification before you update: a verifier started on 16.17.0 after a repaired finding does not know the two questions its report now has to answer.
- The limits are an instruction. Only the triage agent and the second model also work behind a fence, and it still shows the names in `/Applications`, `/Library` and the rest of `/System`.
- A product class named like `SpeedTest.java` counts as a test.

## [16.17.0] - 2026-12-31

Four changes after a trial on another repository: old and new versions compared on real data, less work after a small repair, a clearer limit for that repair, and one standing choice of model.

### Added
- **A comparison of the old and the new version on real data.** A repository may commit one command in `.plumbrule/version-comparison.json` that prints one line per difference between two versions of it. The final `close-round` runs it once over the round's base and the integrated head, before the verifier starts. The verifier accounts for every difference by number: intended, with its card, or a defect. It also says what the new version no longer does, now already in the first verification. In the trial this was the only check that showed a real regression; every test was green. The list may hold private data, so it stays inside `.git` and no cycle document copies it. A repository without the declaration works as before (`references/full-measurements.md`).
- **One standing choice of a Claude family.** `{"delivery": {"claude_model": "opus"}}` in the host's `~/.config/plumbrule/config.json` makes writers, the author of the implementation report and the verifiers run on that family's newest release, in every cycle. Before, each cycle needed a decision file that listed every card, and the report's author could not be chosen at all. The effort follows the strongest card. A flag of one command still wins, and without the setting nothing changes.

### Changed
- **The verifier of a repair in place judges that one commit, not the round again.** The list of cards it answers for is the same as in 16.16.0. It judges the repaired card in full. For a listed card the change reaches, it compares the old and the new behaviour, runs the card's tests and repeats the recorded measurements the change can move. For every other listed card it gives one sentence of evidence that the change does not reach it. On the same repair with 41 cards this took 462,537 tokens and 11 min 45 s instead of 527,773 tokens and 16 min 41 s.
- **A repair in place may also change a file that the verifier's own section about the card names**, by file name alone. A refusal now lists the changed files and the allowed ones. A name without an extension, such as `run`, counts only in backticks or as a path. The limit of 20 lines and one repair per card stays.

### Removed
- After a repair in place the verifier no longer reads the changes of the whole round again, measures no coverage and repeats no mutation probes of cards the repair does not reach. The whole gate and both questions, what the new code no longer does and who uses the change, stay.

### Unchanged
- Older cycles and reports read as before: 96 cycles of this repository and 34 states of a cycle in another one give the same result as in 16.16.0.

### Known and still open
- The comparison runs only in a final close led by Claude, with a declaration committed before the first wave. It is not repeated after a repair in place. One that cannot run, or whose start no launch record names, counts as not run and stops nothing.
- A standing family that does not reach a verifier's level, such as Sonnet or Haiku, is refused with the flags to pass instead.
- The tool checks that the verifier answered, not that the answer is true. When no test and no recorded measurement covers a use of the changed code and the verifier misses it too, the regression passes, as in any review.

## [16.16.0] - 2026-12-31

Two cheaper ways through a cycle: a card the operator declined closes at once, and the small rest of a partial card is repaired in place and then verified.

### Added
- **The operator's "no" closes a card nobody started.** One `rejected` row that quotes the operator's words with their date closes the finding, without a writer, a report or a verification. The tool itself checks that nobody started the card: no dispatch row, no commit and no report names it. A started card goes the way it went before. What cannot be read counts as started.
- **The rest of a `partial` card can be repaired in place**, with `--inline-repair <guide>#IMPL-n`. The limit stays at 20 added and 20 removed lines, once per card. The repository's whole declared gate must pass on a clean copy of the staged tree. Then `launch-verify` starts a fresh verifier on the same report. It reads the whole change, checks the other cards whose commits touched the same files, and answers two separate questions: what the old code did that the new code no longer does, and who uses each changed value or function. A report without these answers is refused. More lines, a second repair of the card or any red check takes the ordinary round.
- `--gate-overlay <path>` lends ignored dependencies, such as `node_modules`, to the gate of a repair in place. It then runs on a clean copy and no longer counts files that earlier waves left in the repository.

In a trial on another repository this took 488,583 tokens and 32 minutes instead of 1,085,466 tokens and 51 minutes for a full round. The verifier found one more, older defect in that card, so it still went to an ordinary round. In a second trial a hidden break of a neighbouring card passed the whole gate, and the verifier stopped it.

### Fixed
- **A contradictory writer status counted as done.** `OK (BLOCKED)` and `OK, FAILED` now mean that the card is not done, with a warning. A sentence that explains an `OK` still passes.
- A clone that a green final close cannot remove is named in a warning. Before, the next close failed without saying why.
- A measurement correction that one verification checked stays checked when the same report is verified again.

### Changed
- A first pass that leaves some of its writers' cards out now names the cards it took in its ledger row.
- Writers and verifiers are told to end a process only by its own number, never by a name or a pattern.

### Unchanged
- Older cycles and reports read as before: 96 cycles of this repository and 34 states of a cycle in another one give the same result as in 16.15.2.

### Known and still open
- A manual change without a dispatch, in a commit without a readable card number (`IMPL-2_timeout`, `[OP-02]`), is not seen as a start.
- The tool checks that the verifier answered, not that the answer is true. When no test covers a use of the changed code and the verifier misses it too, the regression passes, as in any review.
- In a cycle that began before this version, a card that its writer's wave left out counts as started, because older ledger rows do not name the cards.

## [16.15.2] - 2026-12-31

Repairs only. The repair limit now follows the card, and the prepared report no longer leaves out parts its own check asks for.

### Fixed
- **A card could be repaired again past the limit.** One repair wave joins the cards of several agents, and the ledger kept only the agents' names. A second, narrower repair of the same card under another agent was accepted. The ledger row of a repair now names its cards, and the same card again, under any agent or wave, counts as the next attempt. `resume` reads the cards too, so an old run does not start again beside a later repair of its card.
- **The prepared implementation report was incomplete.** It now holds the `Measurement repair supplement` line and the `Class sweeps` table with its cards, findings and sweeps. The author fills in only the results.
- **The report's author gets the text of a writer's report also when one of its cards is not done.** Before, the author got only the path. The cards that are not done are named beside it.
- **The final close that `close-round` prints was refused as printed.** It now carries the `--workflow-dir` and `--trailer` it was missing.
- **A green final close removes its clone, `final-clone`.** The clones stayed in the repository, and a gate that ran there later counted their files and refused a good inline repair. A failed close keeps its clone. An earlier decision (G-184) kept the clones under a freeze that allows a change after a real failure in another repository; this was one.
- **`skill_payload_budget.py` printed 0 B for a repository that is itself one skill.** It now reads a `SKILL.md` at the root, and says so when it finds none.
- With no attempt left, the refusal of another repair names the command for the operator's own grant instead of `prepare`.

### Changed
- `prepare` in a linked worktree prints where it writes its records and the writers' worktrees: in the primary checkout. The place itself is the same as before; `--records-root` changes it.
- Two steps are now written down: how to commit a repository's first gate declaration, and that the next observation follows the `landed` row of an inline repair.

### Unchanged
- The number of attempts, and that only the operator can add one. Older ledgers are read as before: a row without cards is compared by its agents and wave.

### Known and still open
- `close-round` does not suggest `--gate-overlay`. A gate that needs installed packages still has to be given it by hand.
- A repair sent as `planned` work after the limit is spent is refused, but the refusal still names one more attempt, which is refused too.
- A card that needs a decision and gets the answer "no" still goes through a writer, the report and the verification before it can be closed.

## [16.15.1] - 2026-12-31

Repairs only. One word in a writer's report no longer stops the finished work of the other cards.

### Fixed
- **`BLOCKED` in a writer's report closed the whole wave.** `close-round` knew only `OK` and `FAILED`, so a single `IMPL-23: BLOCKED` refused five finished cards beside it. `BLOCKED` now means what `FAILED` means: the card is not done. The command says so in a warning.
- **A spent repair limit led into a dead end.** After a card that was not done, `close-round` named `prepare`, which then refused because the limit was used up. The close now goes on. It lists the cards that are not done, and the report and the verification carry them that way.
- **A refusal at a spent limit names a route that works.** When a writer's report cannot be read and no repair is left, the refusal names the command for the operator's own grant instead of `prepare`.
- **An undone card could be missing from the lists.** When a writer returned its report through `SubagentHandback`, `close-round` accepted it but listed none of its undone cards.
- An operator's grant now counts also when the plan's own limit is 0.
- While repairs are left, the `prepare` that `close-round` prints after a repair wave carries the right attempt number.

### No longer accepted
- Two words given as one status, such as `OK/FAILED` or `OK or FAILED`. They used to count as the first word.

### Unchanged
- The repair limit, and that only the operator can raise it. Any other status word, a missing status or two different ones for one card are still refused. The independent verification reads every card.

### Known and still open
- After one repair wave that joined cards of several agents, a hand-written `--execution-budget` can reserve some of the same cards again without the operator's grant. 16.15.0 behaves the same.
- The prepared implementation report leaves out two parts its own check asks for: the `Measurement repair supplement` line and the `Class sweeps` table. Until this is repaired, its author adds both under `Deviations from plan`.
- When one card of a writer is not done, the report's author gets the path of that writer's report, not its text.

## [16.15.0] - 2026-12-30

After a verification everything is repaired in one wave and closed once. Small repairs need no wave at all, and the toolkit fills in or warns where nothing can be lost.

### Changed
- **One repair wave.** `prepare --verification` takes cards from any wave of the plan and runs them together: one reservation, one `close-round --final`. Agents that share a file, or whose cards depend on each other, also through a card that is not being repaired, become one writer in plan order on the stronger tier. The guide does not change, and a first attempt still follows its waves. The report enters the one gate under every planned wave whose cards the repair carried.
- **Larger inline repairs.** The coordinator may fix a finding directly in up to two files, with at most 20 added and 20 removed lines together (before: one file, 3 lines). The finding names at least one of them. One more test file may come with it and lose at most 3 lines, as before. In a repair of tests alone, a test the finding names may take the 20-line budget. The independent verification still reads the result.
- **The report's author is asked only about comments that were added or changed.** Reports already signed are read as before.
- **Each writer has its own directory for temporary files**, outside its working copy.

### A warning or a filled-in value instead of a refusal
- The staged gate without the `coverage` package runs the tests and warns that nothing was measured. A red test still refuses, and a test that could not run is no longer called red.
- `publish` with a verifier below the required level uses the required one and warns. It never uses a weaker one.
- A repair without `--execution-budget` takes its budget from the ledger.
- `close-round` without `--final` no longer asks for a gate command it would not run. A `cross-module` wave and the final close still require it.

### Fixed
- `publish` gives the reason of the step that stopped, not the name of its log.

### Known and still open
- A finding that an active card already plans cannot be repaired inline.
- An effort the required list does not hold, such as `max`, is still refused for the verifier.
- A repair round prepared as two open waves before 16.14.5 still cannot be closed; how to end it is the operator's decision.

## [16.14.5] - 2026-12-30

A repair only. Two waves of one repair can no longer be prepared side by side, because such a round cannot be closed.

### Fixed
- **`prepare` let a repair round run into a dead end.** It accepted the next wave of a repair while the earlier one was still open. Both waves closed on their own, and then `close-round --final` refused every order with `collections have no sequential base`. `prepare` now refuses the second wave with `WAVE_DRIVER_OPEN_WAVE`, before it reserves anything, and names the `close-round` to run first.

### No longer accepted
- Preparing the next wave of a repair before the previous one is closed. Running a wave again does not wait, and a first attempt is not affected.

### Known and still open
- A repair round already prepared this way with an older version still cannot be closed, and the new run its refusal names does not help. Its commits and records stay valid; how to end it is the operator's decision.

## [16.14.4] - 2026-12-30

Repairs only. An answer of the second model with a part missing no longer passes for a whole one.

### Fixed
- **A cut answer passed.** When the first line of the answer named two items and its text held one or none, `publish` accepted an account of what was left. 16.14.1 refused it. The report now needs a row for as many different numbers as the first line names. The refusal gives both counts and the log beside the answer, where the whole text stands, and the result of `publish` calls the answer `INCOMPLETE`.
- **A bare number settled an item.** A row such as `| 1 | | |` counted. It now has to say in Evidence or Disposition what became of the item.
- **A short reading looked like a full one.** The second model is asked for at least ten cases. An answer that names fewer is called `INCOMPLETE` in its first line and in the result of `publish`. It is a warning: the cycle goes on.
- **A copied plan led the second model to an older cycle.** With an exact copy of an older plan the reading started at the old plan and took in that cycle's changes too. The history of a file now starts where it was copied; an exact move is followed as before.

### No longer accepted
- A `## Second model` row with nothing after its Item cell. The report is refused once; add the missing words and run the same `publish` again.
- A file copied in one commit and removed at its old place in a later one counts as new from the copy. A move in one commit keeps its history.

### Known and still open
- Two closing reviews launched for the same commit, before either is published, each start a reading of their own.

## [16.14.3] - 2026-12-29

Repairs only. No item the second model reports can disappear by the way it is written or counted.

### Fixed
- **An item could vanish by its spelling.** The kinds `new` and `inherited` were read in one exact form. Bold, a capital or another word gave "it reported no problem", and an empty account passed `publish`. Emphasis and case no longer matter. A row of an unknown kind counts as an item, and it, or an answer without its table, is called `INCOMPLETE` in the first line and in the result of `publish`.
- **One item written twice stood for two.** `publish` compared the number of rows. Each item now needs a row of its own, found by its number, and the refusal names the missing numbers.

### No longer accepted
- A `## Second model` table whose Item cells do not start with the item's number. A report written before the update is refused once, with the numbers it lacks; add them and run the same `publish` again.

### Known and still open
- Two closing reviews launched for the same commit, before either is published, each start a reading of their own.

## [16.14.2] - 2026-12-29

Repairs only. The second model reads the right range, and the test suite runs to its end on GitHub.

### Fixed
- **The second model could start at another cycle's plan.** Cycle plans share a template, and `git log --follow` reads a similar file as a copy, so the reading could begin at an older cycle and send and pay for its changes too. 47 of 102 real plans would have started too early. Only an exact move of the plan now leads to an older commit.
- **A reading could be lost on macOS** with "the reader could not be started or its result could not be read": ending a process group that had already finished can answer "Operation not permitted". Measured: 2 of 1,800 commands before, 0 of 1,800 now.
- **History on Git 2.56.** After a merge, `git log --follow` there also lists commits that touch only other files, and one of them could stand for the first write of an operator act. An entry now counts only where it names the file.
- **The tests on GitHub.** The job stopped at its 15-minute limit; the suite needs about an hour there. It now runs four modules at once and has 90 minutes. Tests that need the macOS sandbox are skipped on Linux with their reason.

### No longer done
- GitHub does not check the coverage floor of `references/scratch_workspace.py`. The tests that cover its sandbox need macOS, and without them it reads 77% against a floor of 83%. The local release gate still checks it.
- A cycle plan that one commit both moved and edited gets a warning instead of a reading by the second model. None of the 102 plans was moved that way.

### Known and still open
- An exact, unchanged copy of an older cycle's plan, edited only in a later commit, still leads the second model to the older cycle.

## [16.14.1] - 2026-12-29

A repair of 16.14.0. A good closing review could be refused at its publication.

### Fixed
- `wave_driver.py publish` refused a closing review with `EFF-01 stands in ## Second model and not in ## Findings` when the Evidence of an item merely mentioned an effect of an earlier round. Only the Disposition column now says where an item went. A table without that column is still read whole, and an effect named in Disposition and missing from Findings is still refused.
- That refusal says what to correct. It used to say that no repair existed.
- `impl-guide` prints the `gate-reuse` command with `--root`, which it requires.

### Updating during a cycle
- A cycle stopped by this refusal goes on after the update: run the same `publish` command again. The report does not have to change and no new review is needed.

## [16.14.0] - 2026-12-29

A second model reads every verified change before a cycle closes, and work already done on the same code is not paid for again. No check, edge case or comparison with the old version was dropped.

### Added
- **A reading by a model of the other family, on by default.** When every card is verified, the closing review starts it beside itself: Codex reads what Claude wrote, Claude reads what Codex wrote. It looks for lost behaviour, untested cases and problems between the parts, and reports only what it reproduced. The review repeats each new item; a confirmed one is an ordinary `EFF` that opens the next round, also when the budget is spent, and an inherited one stays in the report.
  - **It sends the tracked files of the change's base and head to OpenAI or Anthropic**, and the Goal and Business acceptance criteria sections of the Goal document, without history, untracked files, plans or reports. `open-cycle` says so before anything is sent. The file `.plumbrule/second-model-off`, committed or only in the main checkout, turns it off.
  - A missing program, login, subscription, limit, sandbox or answer, or 40 minutes without one, is a warning in the report and in `publish`; the cycle goes on and the report never calls it a reading.
- `gate-run` records under `unread_reads` which documents declared unread the gate opened. One such document refuses reuse of the run.
- `open-cycle` prints `full_gate_boundary`: `declared`, `missing` or `malformed`.

### Changed
- **A green gate survives a commit of cycle documents** in a repository whose tests do not read them. The planner of the first guide settles that with two searches and returns the declaration; it used to be left to the operator and was usually missing.
- **One command that is both the tests and the quality gates runs once.** Its run was recorded as `full regression` only, so the verifier was refused for `quality gates` and ran it again. The same command now answers for both; a separate quality command still needs its own run.
- **The author of the implementation report** gets the round's evidence in one file, quoted: the attempted cards, the verifier's words, the writers' reports and the diff, and the shape of each answer.
- **The closing review** reads the whole-tree gate and the recorded probes of unchanged code instead of running them again. Its own questions stay whole.
- One Markdown text is parsed once while a check reads it again and again: the check of a closing report took 31 s instead of 55 s.

### Fixed
- A card called `verified` that its attempt did not cover counted in a committed report and was refused in a draft. One rule answers both, and `resume` names the card.
- Code, a manifest such as `package.json`, a link, an executable or a removed document under a declared directory no longer passes as an unread document.
- The GitHub workflow: since 2026-07-30 GitHub refused the file for `runner.temp` in a job's `env`, so no test has run there since. The documents blamed unpaid billing of a private repository; the repository is public.

### Updating during a cycle
- A cycle opened before this version sends no code, because nobody was told; it gets a warning instead.
- A gate run recorded before this version is not reused across documents declared `unread`; the gate runs once more.
- Going back in the middle of a cycle was not tried. The older version refuses a run record that has `unread_reads` and runs the gate again.

### Known limits
- The second model has no installed packages of your project (`node_modules`, `.venv`), so tests that need them do not run in its copy. Its first line says so.
- It needs macOS: elsewhere there is no native sandbox and the step ends with a warning.
- The measurement sees opened files, not a listing of names, a test of existence or a read through Git. Those rest on the planner's searches.
- A confirmed new problem opens a round also when it is below the severity floor of the cycle, as every `EFF` does.
- Whether GitHub now runs the workflow is known only after the first push of this version.

## [16.13.20] - 2026-12-29

A cycle needs fewer commands from the session that runs it, and the tool writes down what it already knows. Who judges, how many agents judge and what makes a card verified did not change.

### Added
- **`wave_driver.py publish <launch directory>`** is the one command after the author of a report has finished. It records the launch, commits the report, writes the observation and prepares the launch of the next agent, which you start. It runs the same commands as before, so each check still refuses. A stopped call is repeated with the same command and goes on from the step that failed.
- **`round_close.py open-cycle`** makes the Goal document, the cycle plan and the ledger from a guide and a short Goal draft, commits them and prints the first `prepare` command. Files another session left at these paths, on disk or only staged, stop it untouched.

### Changed
- **`report-kit` fills in the implementation report** from the collected wave: commits, files, tests, gate runs, cost. The author writes `judgment.json` and runs `report_kit.py sign`. What the records do not say stays open and stops the signature. A recorded value is replaced only with a reason under `Deviations from plan`.
- `launch-verify` and `launch-outcome` put a checkout into a `--target` that is missing or empty. An empty folder used to be reported as ready without any code in it.
- A card can be named by its `docs/plumbrule/…` path, and a relative `resume --ledger` is also looked for under `--root`.
- Evidence that claims files for a card without any (or none for a card with files), or quotes a reading of another commit, is refused in every new report draft.

### Removed
- **The Claude Workflow stage that waited for Codex (the "launcher").** Waves have started Codex directly since 16.12.81. **A wave prepared the old way can no longer be collected, resumed or closed**: it stops with `DELEGATED_LAUNCHER_REMOVED` and has to be prepared again.
- The older facts format of `round_close.py report` with `--skill`, and the hand-run `stage-row`, `report-route` and `signer-decisions`. `report-kit` and `publish` do this work; the stage table is written by `prepare`, `close-round` and the closing observation.
- The identity-only form of `package-preflight`: `--root`, `--ledger` and `--stages` are now required.
- `--collect` of `launch-verify` and `launch-outcome` for Antigravity; `publish` admits the collection.

### Updating during a cycle
A cycle started on 16.13.19 can be finished with this version. A verification or outcome review launched by 16.13.19 is published by hand once; the refusal of `publish` prints the commands. An Antigravity judgment launched by 16.13.19 has to be launched again. Close every wave that has started before you update: closing with this version a wave whose writers 16.13.19 started was not tried, and neither was going back in the middle of a cycle.

### Known limits
- After a verification that did not pass, the launch of the repair round is still put together by hand from several commands.
- An `open-cycle` that was killed can leave files behind. The next call refuses and names them; delete them and run it again.
- In a repository without `.plumbrule/integration-gate.json`, `close-round --final` needs `--gate-command`, and the printed template does not say so. Without `.plumbrule/full-gate-boundary.json` the verifier runs the tests again after the report commit.
- The Antigravity steps were checked on recorded runs only.

### Verification
- The states of 197 recorded cycles are byte for byte those of 16.13.19, 527 recorded launches get the same answer, and none of 1,413 open findings is lost.
- Seven live trials on copies of a small repository, with two small tasks, one for Claude and another for Codex, each the same before and after: two trials before the change, four during it, one on the final code (with Claude). To the first verified round the session that runs the cycle made 54 calls instead of 79 with Claude and 57 instead of 83 with Codex, in 30 and 29 minutes instead of 36. **A shorter whole cycle is not confirmed**: 46 minutes with two rounds against 39 with one (Claude), 35 against 40 (Codex), and the trials differ among themselves by more than that.
- The trial on the final code met no refusal of a new command; every card was verified and every effect achieved. Its first verification found a real defect that the green tests had missed.
- A second model read the change four times. The last small corrections were read only by their author and have tests.

### Size
- 43,953 statements against 43,619 in 16.13.19, both counted now in the same way; the instruction texts are about 6 kB smaller.

## [16.13.19] - 2026-12-28

One reader now says where a cycle stands. `resume`, `observe`, the launches and the closing checks used to ask two mechanisms that sometimes contradicted each other and stopped work for no reason. The older one is gone.

**Before you update: close every wave that has started.** A writer prepared by 16.13.18 cannot be resumed by this version (`changed since prepare`). The same holds for going back.

### Removed
- **`round_close.py terminal` and the final attestation of a whole cycle** by a separate protected session, with `tools/terminal_owner.py` and `tools/terminal_recovery.py`. The independent verification of the cards and the closing outcome review stay. `resume` prints `cycle_complete`.
- The replay of the whole cycle before each launch (the phase machine).
- The separate accounting file of effects (`--outcome-accounting`), the dry run of a plan, the repeated closing audit of the `full` route, the metadata correction block and the limit of one attempt for an inline repair.

### Changed
- **The closing outcome review also judges the business criteria of the Goal.** A new outcome report without one judgment and its evidence for each criterion is refused. Committed reports read as before.
- **A card with an open question to the operator waits** until an approved row in `docs/audits/operator-decisions-*.md` answers it. "Not yet" is no answer. `resume` says what to write.
- An approved budget amendment or resumption act counts without being named in the command.
- A ledger row that was edited by hand stops the next launch, and an attempt that already has its report goes to verification instead of starting twice.
- The last row of the stage table names the reports of a finished cycle; it used to keep "in flight" and "owed".
- `launch-outcome --target` creates a missing checkout, and `launch-verify` refuses one inside the repository before its first step. The steps after a final close can be followed as printed, up to the last observation.
- The instructions no longer contradict each other on who commits, the model alias of the protected launches, where the cycle plan lives, a source report without a specification, the inventory file and a repository without `CLAUDE.md`.

### Known limits
- A card named by its `docs/plumbrule/…` path is refused before a repair launch; its bare `IMPL-n` works. Same in 16.13.18.
- An approved row about another matter that names only one card releases that card.
- The printed steps after a final close do not cover Antigravity.
- Not tried: closing with one version a wave whose writers the other one started.

### Verification
- On 197 real cycles the same 134 are complete as in 16.13.18. Of 527 real launches it admits 431 (16.13.18: 422): 29 more, and 20 it now stops, 13 of them because a question to the operator has no answer. No open finding out of 1,413 is lost.
- Two small real cycles went from the request to `cycle_complete` in about 40 minutes and one round each, one with Claude as the writer and one with Codex.
- Every part was read by a model or a session that did not write it.

### Size
- 44,101 statements against 47,616 in 16.13.18.

## [16.13.18] - 2026-12-26

A plan gets fewer needless repairs. Before a plan is written, a fresh agent sorts the findings of the audits into repairs, repairs at the source and known limitations. A second model of the other family reads what it rejected.

### Added
- **The sorting agent.** `references/finding-triage.md` is its prompt, `tools/triage-run.sh` starts it on a copy of one commit: its trials run in a sandbox without network and without access to the home directories. `references/judgment-routing.md` says when and how. A session that may not start the script gives the prompt to an ordinary agent, which tries nothing out and rejects nothing for good.
- **Known limitation, a state of an open finding** (`G-493`). `finding_guard.py open` lists it with the guide that says so, `resume` and `progress` print it, also in a finished cycle, and it does not hold up the end of the cycle. It never covers what the operator asked for (`OP`), what a verification found (`IV`) or an effect (`EFF`). The second model has to agree to the exact finding; one it disputes the first agent judges again, and that answer is final. A committed row of the operator restores a finding for good.
- `impl-verify` names up to five things a round made superfluous. `outcome-review` asks whether the same place came back for repair.

### Changed
- **From the third repair of the same decision within 30 days only its source may be repaired.** No more exceptions beside exceptions.
- `pragmatic-review` answers in the conversation and saves no report. A failure on record is evidence for keeping a thing and no longer rules its removal out.
- `toolkit-repair` writes its own defect report, `toolkit-defect-report-v{N}.md`, without a run of `pragmatic-review`.
- **The size of the skill texts is measured live** against the same four limits per family (`ceiling_bytes` in `tests/fixtures/skill-behaviour/families.json`). `tools/skill_payload_budget.py` prints one line when less than 10% is left.
- A session in this repository may start the sorting agent without asking each time (`.claude/settings.json`), by the operator's word of 2026-12-26. Another repository needs its own entry.

### Removed
- The count of attempts per subject, and with it the question to the operator before a third attempt. He is asked when a decision already repaired at its source needs repair again.
- The recorded text sizes and their history: `context-budget.json`, `tools/context_budget_rerecord.py` and the `context` step of `close` and `close-round`. `--no-context-budget` is accepted and does nothing. **`--skip context=…` is refused; leave it out.**
- The written reason that a family with less than 10% room needed.

### Known limits
- In the trials on four audits with 67 findings, 15 of them real, the agent alone kept 11 to 12 of the real ones; with the second model 14 of 15. It rejected 47 of 52 needless ones. One real finding was lost, so read the rejected lines in the plan.
- It tends to reject a finding about an ordinary edit of a template that no test guards.
- With a rejected finding in a committed guide, `finding_guard.py open` takes about 20 seconds instead of 5 in this repository.
- A restoration without a Handoff is a draft, as every such report, and restores nothing.

### Verification
- An independent session attacked the new state twice; every way it found to a false "complete" is closed and has a test. A second model read the whole change. On this repository the open list, 96 cycles and 137 outputs of `progress` are the same as in 16.13.17.

### Size
- 47,616 statements against 48,002 in 16.13.17.

## [16.13.17] - 2026-12-26

A finished cycle closes. Until now `resume`, `observe`, `progress` and the closing check each worked out the state of a cycle in their own way, and often refused what an earlier version had accepted in a commit. One reader, `tools/cycle_fold.py`, now gives all of them one state. This is the first part of package P2 of the source-repair program; the old phase machine still guards the launches and leaves with the second part.

### Changed
- **`resume` says what is, not only what is wrong.** It prints a state for every lawful history, a squash and an unrelated malformed report included. What is missing stands in `owed` (exit 0). What disagrees stands in `contradictions`, all of it in one run (exit 1). It names a launch only when the check that guards the launch admits it, and it finds the closing outcomes by itself.
- **"Complete" needs evidence.** A finding counts as measured only when its row says `achieved` or an `EFF` names it. An open finding at or above the floor needs a card or a decision. The last verification needs `PASS` in every global check. A card is as good as its newest measured verdict.
- **What was committed stays.** A deleted report, a rewritten measurement, a rewritten decision and a rewritten ledger row are found on every reading.
- **`observe` computes its row** and never writes `success` while work is owed. It takes only the next row number, so a command typed twice writes one row.
- **`progress` shows the same state as `resume`**, contradictions included, and exits 0 with them.
- **Drafts are checked before the commit.** A verification that misses a card, drops an open `IV` or hides a downgrade is refused while it can still be edited, and so is a closing outcome that leaves something owed or measures a finding of another report. A `landed` repair of a finding from another report is closed by its decision row and not measured again.

### Removed
- `round_close.py correct-head` and `correct-source`. A report with a wrong previous head or other `Source reports` is accepted as committed. Corrections written earlier stay readable.
- `limit_seconds` in `.plumbrule/integration-gate.json` with `HOST_GATE_LIMIT` and exit 124 (`G-478`). **A declaration that still holds the key is refused, and then every `gate-run` refuses.** None of 63 checkouts on the maintainer's host has it.
- The need to pass `--target-subset`, `--outcome` and `--outcome-accounting` for a reading. The launch checks still use the last two.

### Read this before you update
- **The first real use is a trial.** Update one computer first. Until a real cycle has closed there, do not work on one cycle from two computers.
- **Going back to 16.13.16 works, with three exceptions.** 16.13.16 does not read an attempt context that this version saved. A cycle with an open effect needs its accounting file again. It may refuse a cycle that this version calls complete.
- **A cycle whose newest row ends at an operator gate now says so.** `resume` answers `OPERATOR GATE` where 16.13.16 offered the next repair. After the operator's decision write one row with `observe --terminator none`. The cycle goes on, unless that row is the second one in a row in which nothing moved: then it is a stall, as in 16.13.16, and needs a new scope.
- An open repair or effect attempt with a saved attempt context goes on after the update. On another computer that still has the older version, run `git fetch` in the toolkit: a report signed here names a commit that computer does not have yet.
- `progress` is slower, because it reads the whole state: 3 to 18 seconds instead of 1 to 2 in the repositories measured, 30 instead of 11 in this one. `resume` takes about a third less time than before in most of them.

### Known limits
- **Not every old refusal is gone.** Of 37 earlier findings of the kind "accepted once, refused later", the design prevents 19 and a part of 5 more.
- Named by 16.13.16 and no longer refused: missing package fields in a report, other `Source reports`, and a failed global check that a later round crossed without permission. The last one is a printed line.
- Two root outcomes that each report an effect, and two effects one after the other in one row, still have no way on. That comes with the second part.
- With two source reports, launch the second closing outcome before you write the next ledger row. `resume` says so; a row written by hand in between makes the launch refuse, as before.
- A wrong decision about a finding of a verification or implementation report, once committed, stays a contradiction after it is corrected in place. The commit check refuses it before that.
- A report of other work that quotes the heading of a decision register and names a guide or report of a cycle as its Source makes its own open finding owed in that cycle.
- **The code did not get smaller yet.** 48,002 statements, against 47,651 in 16.13.16; both size limits are due at the end of the package (`G-482`).

### Verification
- Nine of the eleven cards passed the cycle's fourth and last verification. `IMPL-3` and `IMPL-7` were `partial` in it. Both were repaired after the last round and passed an independent check outside the cycle (`G-492`). The cycle therefore stays open, without its closing outcome, until the second part measures both cards again.
- 4,140 questions put to 16.13.16's code and to this one on 15 copies of real repositories, and 22,483 synthetic histories. Of 334 readings with `resume`, 164 went from refused to complete, 37 from refused to open, 10 from open to complete; none that was complete is refused or open now. The last repair changed none of the 4,140 answers.
- 197 real cycles read with the version before the last repair and after it: no difference.

## [16.13.16] - 2026-12-24

Repairs 16.13.15, which lost five things when it made the shared memory simpler. Above all, a session note no longer had to name its evidence: a note about a delivery without a single commit passed the check. A comparison of the old and the new behaviour on the same notes found the losses; the green tests of 16.13.15 did not.

### Fixed
- **Evidence.** A format 4 note needs the section `## Dowody i źródła` with at least one line of text. "There is no evidence, because …" counts.
- **Search phrases.** `retrieval` is required again, with at least three phrases.
- **Commits and files.** A `repo:` reference in `artifacts` or `supersedes` to a commit or a path that does not exist fails the check of a single note and is a warning in the review of a whole vault. The check says nothing about a repository it does not know.
- **Older notes.** The check of a single note named before the cutover follows the format in that note's own header. In 16.13.15 every edit of such a note gave a false "expected session_contract: 4", which invited a rewrite. A note in a format that is no longer checked gives one warning.
- **Decisions.** `brain-memory` asks again whom and what a decision applies to, and what was rejected.
- **A note that cannot be written.** The managed instruction block tells every session to report that with the exact reason.

### Removed
- `receipt_profile` with its `thin` and `durable` profiles, their size limits and the limit of three references for a short note, from `brain-memory` and `session-wrap-up`. They cut notes short, and the vault's manifest does not know the field. What belongs in a short and in a full note stays. In format 3 notes a declared profile is checked as before.

### To do on each host
- Run `brain-memory/setup/setup.sh` again with your present profile: the instruction block changed.

### Known limits
- References inside the text of the evidence section are not checked.

### Verification
- Each of the five losses has a test that fails on 16.13.15.
- The check of a real vault in format 3 gives the same output as 16.13.15, line by line. Among 403 notes checked one by one, 400 false format errors are gone, and no note that was right before gets a new error.
- The hook and the block together have 1,865 characters in Claude Code and 1,959 in Codex.

### Size
- No byte changed in `tools/*.py` and `references/*.py`.

## [16.13.15] - 2026-12-24

Shared memory gets simpler: a shorter session note, no session index of its own, and session-start instructions less than half as long. An ordinary change without a review cycle, read by independent reviewers before the release.

### Added
- **Session note format 4.** Eight header fields (`type`, `session_contract`, `occurred_at`, `tool`, `topic`, `outcome`, `delivery_state`, `semantic_summary`) and two sections, `## Cel` and `## Co ustalono`. `tool` may be `antigravity`. A `vault:` reference in `artifacts` or `supersedes` that leads nowhere fails the check of a single note and is a warning in the review of a whole vault. `repo:` references are not read. The vault's own manifest decides which format is in force; nothing changes until it says 4.

### Changed
- **What every session is told.** The managed block carries the instructions once and the start hook gives only the vault path and the skill: 1,796 characters instead of 4,649 in Claude Code, 1,890 instead of 4,856 in Codex. Nobody is asked to read the whole `AI/Working-Agreement.md` any more: the rules are read from `AI/Rules/`, also by the review and delivery skills.
- **`memory-curate`** reads the headers of the notes and writes nothing to the vault before you confirm.
- A cutover with an impossible date or time gives a warning. Before, it switched the check of all notes off in silence. `--since` refuses such a value.
- The warning about files whose name is not a session name now names them.

### Fixed
- **The check after writing a note was silent on a host whose configuration has no `skills_root`,** a field no installer writes. The hook now starts the doctor from the installed `brain-memory` skill.
- A list or a mapping in `tool` or `outcome` is reported as a wrong field. Before, the check crashed.

### Removed
- The session index and the search over it: `doctor.sh --retrieve`, `--refresh-index` and `--benchmark` with their options. Search goes through the MCP server `brain-vault`, or `rg` over `AI/Sessions/` when that is unavailable.
- Session note format 2.

### To do on each host
- Run `brain-memory/setup/setup.sh` again with your present profile: the hooks and the instruction blocks are copies. Codex may ask you to trust its changed hook.

### Known limits
- `install.sh` (guardian registration), `references/guardian-mode.md` and `session-learnings` still read `skills_root`.

### Verification
- The check of format 3 notes gives the same output as 16.13.14 on a real vault, except for the one line that now names files.
- Seven planted defects in format 4 each give one error, and 20 real notes rewritten to it pass.

### Size
- `session_quality.py` and `doctor.sh` together have 795 lines fewer. No byte changed in `tools/*.py` and `references/*.py`.

## [16.13.14] - 2026-12-24

Code reviews follow the calls made under a lock, count a defect over the whole repository and ask whether a skill starts at all; writers put no toolkit ids into a project's code and tests ([source](docs/audits/operator-findings-20261223-2215-consumer-quality-q.md) and its [second part](docs/audits/operator-findings-20261223-2255-full-gate-status-q.md), verifications [1](docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-verify-report-20261224-0119.md) and [2](docs/impl-guides/consumer-quality-q-impl-guide-20261223-2245-verify-report-20261224-0203.md), [outcome](docs/audits/outcome-review-operator-findings-20261223-2215-consumer-quality-q-20261224-0215.md), decisions [G-490](docs/audits/operator-decisions-20261223-2255-lane-q-gate-wording.md) and [G-491](docs/audits/operator-decisions-20261224-0025-lane-q-consent-rule-rejected.md)). Lane Q of the source-repair program. Text and tests only.

### Changed
- **Locks.** For every lock a review follows each call made while the lock is held to its end, stored callbacks included, and writes down where the calls end. A lock whose calls were not opened is "not followed", never "safe". On 2026-12-22 a review with Opus 5.5 praised the locking of a program that froze itself. Counting that review, the old text missed the deadlock three times out of three on that model; the new text found it twice out of twice. Opus 5.6 found it with both texts.
- **Skills and agents.** A review asks for a test in which a request in the user's own words, without the command name, starts the right skill, and a similar request does not. The old text never asked: 0 of 2 reviews noticed the gap, now 2 of 2.
- **Sweeps.** Every example in the report templates of the reviews and of `impl-verify` searches the whole repository instead of `src`. Authors copy the examples, and the counts looked complete when they were not.
- **No toolkit ids in the project.** Ids from the toolkit's guides and reports (`IMPL-3`, `CR-07`, `UX-12`) stay out of code, tests and test names, also where earlier rounds left some; a test name says what the code does. The id stays in the commit message, the guide and the report. In a repository whose tests already carried ids, writers added 10 such lines per run before and none now. Existing ids are neither a finding nor a clean-up order.
- **The project's full gate.** A review report gives its real exit status, or says "not run" and why. A smaller command never stands for it. What a review may run does not change and needs no new consent: a finding that asked for one came from an error in our brief, and the operator rejected it (`G-491`).
- **Agent runs.** A review asks for one total ceiling of agents or spend per run, beside the limit of each loop.
- **Cards** name the cause of a defect, the one owner of the logic and what the card deletes.
- **Verification** looks for a repaired defect beyond the card's files, also when the source calls it `singular`.
- **Grades.** The last grades outside critical, medium and low are gone.

### Known limits
- Each scenario ran twice: enough to see a clear change, not a rate. For the last four changes above and for the gate, agents already behaved this way in most runs; the text now asks for it.
- Agents do not always follow the example sweeps. In the review and verification scenarios all eight reports searched the whole repository; in a side scenario four of eight still had one sweep over named directories. No missed instance is known.
- The review skills have 167 bytes left under their context ceiling.

### Verification
- All four cards independently verified in two rounds. A fresh owner measured the effects: all eight at their targets, with no new finding.
- The committed histories of 20 consumer repositories were read with 16.13.13 and with this code: 2,710 of 2,710 readings are equal.

### Size
- No byte changed in `tools/*.py` and `references/*.py`.

## [16.13.13] - 2026-12-23

The guardian takes in, commissions and answers; the session that delivers a fix releases it; a repository can declare its own gate; and repairs start from the cause ([source](docs/audits/operator-findings-20261222-2140-source-repair-p1.md), verifications [1](docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1444.md), [2](docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1726.md) and [3](docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-verify-report-20261223-1916.md), [outcome](docs/audits/outcome-review-operator-findings-20261222-2140-source-repair-p1-20261223-2000.md), decisions [G-473](docs/audits/operator-decisions-20261223-1055-undeclared-gate-class.md), [G-478](docs/audits/operator-decisions-20261223-1733-gate-limit-rejected.md) and [G-479](docs/audits/operator-decisions-20261223-1936-codex-close-gate.md) with its [source correction](docs/audits/operator-decisions-20261223-1941-g479-source-correction.md)). First package of the source-repair program.

### Added
- **A repository can declare its gate** in one committed file, `.plumbrule/integration-gate.json`: the command (`argv`), why it is the gate (`reason`) and how much of the host it needs (`lock_class`: `light`, `medium` or `heavy`). `gate-run`, the staged gate, the inline and targeted gates and `close-round` read it. `close-round` reads it as it stood before the round began, so a round cannot change the class of its own gate, also when `--gate-command` is typed. Without a file nothing changes.
- **`guardian_host.py reply {id} interim '{text}'`** answers a request and leaves it open for the final reply.

### Changed
- **The guardian only takes in, commissions and answers.** Every admitted fix, inline-sized ones included, runs in its own tmux session. The session that delivered a fix releases it, one release at a time under one held heavy block (`references/guardian-mode.md` sections 8 and 9).
- **A request belongs to the toolkit root, not to one guardian process.** A new guardian inherits open requests, a client can read its answer after the guardian is gone, and a claimed request does not expire.
- **`start` replaces a dead leftover**: a `plumbrule-guardian` pane without a marker, a binding or a child process, running only a shell. A guardian is recognised by marker, pane and stamp, whatever its directory or process name, also when its directory was deleted.
- **The inline route runs the declared gate**, so it also works where tests are plain scripts or pytest files. `--commit-index` with a gated form accepts `--allow-project-gate`. The refusal of a file no test reaches names the declaration as a way out.
- **`toolkit-repair` starts from the cause**: a fresh agent diagnoses from the symptom and the evidence, never from a proposed patch; four questions replace the text census; the second failure of a class stops features in that area until the cause is gone.
- **A `Read how` cell that begins with an assignment** (`PATH=… python3 …`) is read as its command, so an undeclared proxy behind it is refused in a new report.
- **A new finding with a `Prior fix:` relation `a`, `b` or `c` cannot be `singular`.**

### Removed
- `gate-run --lock-class`, and `gh-login` and `gh-owner` of `guardian_host.py`: a releasing session checks the owner itself.

### What to do
- **If you pass `gate-run --lock-class`** (the 16.13.10 notes suggested it): declare `lock_class` in `.plumbrule/integration-gate.json`, or set `PLUMBRULE_HOST_GATE_CLASS`. The declaration wins over the variable, and the variable over the automatic choice.
- **To declare a gate**, commit for example `{"schema": "plumbrule-integration-gate-v1", "argv": ["./check.sh"], "reason": "why this is the gate", "lock_class": "medium"}`. Running it needs the opt-in `PLUMBRULE_ALLOW_PROJECT_GATE=1`.
- **A guardian started before this release** keeps its binding and its inbox, but its prompt holds the old role. Tell it, or restart it.

### Known limits
- **Final close by Codex**: it reads the declaration at its own wave's base. When an earlier wave of the same round changed the declaration, that gate holds the changed class; the gate's result stays true (`G-479`). The program's second package takes this.
- **`limit_seconds`** in the declaration is accepted but not supported and will be removed (`G-478`): a gate that ignores SIGTERM and keeps starting processes can outlive it. Do not rely on it.
- `gate-run`, the staged gate and the inline gate read the declaration at HEAD.

### Verification
- 11 of 13 cards independently verified. `OP-10` is rejected and `OP-09` discharged by the operator, each with one card left `partial`. A fresh owner measured all twelve source effects at their targets, and found no new finding.
- The committed histories of 20 consumer repositories were read with 16.13.12 and with this code: 2,608 of 2,617 readings are equal. The other nine are committed reports in which the new reader sees an undeclared proxy; no verdict changed, because committed reports are not judged again.

### Size
- 265 statements and 8,285 B more in `tools/*.py` and `references/*.py` than 16.13.12. 9,534 B are free under the cap. The program asks its second and third packages, not this one, to end smaller than they started.

## [16.13.12] - 2026-12-23

Verifiers stop repeating a green suite, and every wide test run now queues for the host ([reviews v187](docs/audits/pragmatic-review-report-v187.md), [v188](docs/audits/pragmatic-review-report-v188.md) and [v189](docs/audits/pragmatic-review-report-v189.md), [decision](docs/audits/operator-decisions-20261223-1413-v187-v188-v189-landed.md)).

### Changed
- **A wide pool of test modules takes its own share of the host (v189 `CR-01`)**: a wave close's reach steps, the targeted gate, `concurrent_test_run.py --module` and shallower depths ran up to 18 modules at once without a place in the queue, beside a whole gate that held every slot. The pool now takes slots by how many modules run at once. A set too small to fill the host runs on a third of it. Under a holder the same modules run on what that holder has, fewer at a time.
- **A final close no longer writes the last wave's "collected" row (v187 `CR-01`)**: that commit came after the green gates, so `gate-reuse` refused the run and the verifier ran the whole suite again, in nine measured rounds out of nine. A verifier can now reuse the close's run. Rows of earlier waves stay. This narrows `OP-02` of the run-wave readability request accepted on 2026-12-19, which asked for the row after every close that ends `ok`.
- **Two gates run by hand share one hold (v188 `CR-01`)**: `impl-verify` and `references/full-measurements.md` tell whoever runs the whole suite and the quality gates themselves to start both from one script under one heavy hold of `host_gate_lock.py`.

### What to do
- Nothing in most repositories.
- A verifier in a repository without `.plumbrule/full-gate-boundary.json` still repeats the gate, because the report commit alone already changes the compared tree. To allow reuse, commit a boundary file that is true for that repository (`references/protected-delivery-evidence.md`, "Full-gate evidence").

### What you will notice
- A wave close or a targeted gate that runs four or more modules at once can now wait for the host. The two reach halves of one close wait once, together. On a host with 6 slots, up to 3 modules at once take no slot and never wait. The share follows the host's cores.
- While a whole gate runs, no other wide pool of the toolkit's runner runs beside it.
- Between a final close and the implementation report, the stage table still says "launched" for the last wave. The close's handover shows that it is collected.
- A `HOST_GATE_UNHELD` line means a pool ran without a slot because its sandbox cannot open the lock files. A whole gate still refuses there.

### Size
- 31 statements and 2,837 B more in `tools/*.py` and `references/*.py` than 16.13.11. 17,819 B are free under the cap.

### Known limits
- Several runs of up to one slot at the same time are not counted.
- A module started without the runner, for example with `python3 -m unittest`, takes no slot.
- A close or gate already running keeps the code it started with.
- The hold for two gates run by hand is an instruction. Nothing enforces it.
- v182 `CR-01` and `CR-03` stay open.

## [16.13.11] - 2026-12-23

An unused mechanism goes, a final close waits for the host once, and code reviews share one severity scale ([review v183](docs/audits/pragmatic-review-report-v183.md), [verification](docs/impl-guides/observer-json-removal-impl-guide-20261223-1000-verify-report-20261223-1255.md), [outcome](docs/audits/outcome-review-pragmatic-review-report-v183-20261223-1336.md); [reviews v185](docs/audits/pragmatic-review-report-v185.md) and [v186](docs/audits/pragmatic-review-report-v186.md), [decision](docs/audits/operator-decisions-20261223-1241-v185-cr01-v186-cr01-landed.md)).

### Removed
- **`--observer-json` of `finding_guard.py check` and `lifecycle_gate_dispatch.py --execute` (v183 `CR-01`)**: each appended one JSON line about its own run, left over from an experiment of August 2026. Nothing but its own tests used it. The flag, the line writers, the parser, the splitters, the counter behind them, nine tests and the text that described them are gone. Both commands now answer the flag with `unrecognized arguments` and exit 2.

### Changed
- **A final close holds the host once for both of its gates (v186 `CR-01`)**: `wave_driver.py close-round --final` gave the host back after the whole suite and queued again for the quality gates, which take seconds. One hold now covers both, and a failure or a stop ends it.
- **One severity scale for the three code reviews (v185 `CR-01`)**: `references/review-areas.md` now says what critical, medium and low mean. A latent case is low unless it would destroy stored data, lose money, breach security, or report a false pass or figure.

### What to do
- Nothing. No consumer repository needs a change.

### Unchanged
- Verdicts, refusals, exit statuses and ordinary output of the guard and the dispatcher. The independent verifier compared 16.13.9 with the deletion in 390 cases on copies of 13 repositories and found no difference. The comparison ran before 16.13.10 and the two changes above were merged in.

### Size
- 13,848 B and 170 statements less in `tools/*.py` and `references/*.py` than 16.13.10: the deletion takes 16,136 B and 190 statements, and the change to the close adds 2,288 B and 20. 20,656 B are free under the cap.

### Known limits
- A close already running keeps the driver it started with, and waits twice as before.
- The verifier and the outcome review can still each repeat the full suite of a round, because the close commits one more file after its own gate.
- Review v183 spells the full SHA of 16.13.9 wrongly. The commit is `a50d0c70e0dc13e6b2a524495552d82e85fc6f7a`; the readings do not depend on it.
- v182 `CR-01` and `CR-03` stay open.

## [16.13.10] - 2026-12-23

Whole gates stop queueing behind each other ([review v184](docs/audits/pragmatic-review-report-v184.md), [decision](docs/audits/operator-decisions-20261223-1055-v184-cr01-v182-cr02-landed.md)): `gate-run` took the whole host for every gate, including gates of seconds.

### Changed
- **`gate-run` without a class classifies the gate from its command (v184 `CR-01`)**: `round_evidence.py gate-run` took every slot of the host queue unless `--lock-class` was given. It now reads the command. A command it does not recognise takes 2 slots, so on a host with 6 slots up to three such gates run side by side. The toolkit's own suite (`concurrent_test_run.py`) and `pytest` with `-n auto`, `-n logical` or at least 8 workers still take the whole host.
- **A command inside a shell string is read too (v184 `CR-01`)**: `sh -c 'pytest -n auto'` now takes the whole host, in `gate-run` and in `host_gate_lock.py run`, where it took one slot before.
- **The outcome skill says that a finding closed by a `discharged` row is measured (v182 `CR-02`)**: the closing check already required it.

### What to do
- Nothing for most repositories. If a gate needs the whole machine, for example because a script starts parallel tests or the gate measures time, pass `--lock-class heavy` to `gate-run` or set `PLUMBRULE_HOST_GATE_CLASS=heavy`. That restores the old behaviour for this gate.

### Unchanged
- An explicit class wins. Protected `gate` and `acceptance` measurements still take the whole host by default, and `host_gate_lock.py run` without a class still gives one slot to a command it does not recognise.

### Known limits
- A script that starts a parallel test runner by itself is not read; it takes 2 slots.
- Gates that now run side by side share the processor, so a single gate can take longer than it did alone.
- `references/runtime-execution.md` still says that two full gates never run at the same time. That is now true only for gates that take the whole host.
- A finished cycle with a finding the operator rejected still cannot record its closing outcome (v182 `CR-01`, open). This release does not repair it.

## [16.13.9] - 2026-12-23

Consumer hotfix release ([review v181](docs/audits/pragmatic-review-report-v181.md), [decision](docs/audits/operator-decisions-20261223-0814-v181-landed.md)): a finished cycle could not record its closing outcome.

### Fixed
- **A committed in-flight row that names the starting round is replayed (v181 `CR-01`)**: `round_close.py` replays an `implement` row one round back, so a row written with the ledger's starting round fell before the ledger began and the cycle could never close. It now replays at the starting round. Change of verdict: these rows were refused as `expected ledger observation 1, got 2` and are now accepted; no other committed row reads differently. A row rewritten after its first commit is still refused.
- **`observe` refuses such a row when it is written (v181 `CR-02`)**: before the first verification it checked only the row's targets. It now refuses a round `resume` could never replay and names the lawful one.
- **A refused round names the right one (v181 `CR-03`)**: after a verification, the same slip was refused as contradictory ledger deltas with no route. The refusal now carries the round to use. An in-flight row recorded after its own round was verified is refused too.
- **A controls table no longer ends a cycle (v181 `CR-04`)**: a table in an outcome report's `## Measurements` that shares only the `Finding` column with the measurements is read as another table. A changed schema, a duplicate measurement and a missing one are still refused. This is a temporary repair; `CR-05`, one owner for reading Markdown tables, stays open.

### Removed
- **Dead code**: `references/finding_guard.py::_role_d2_trusted_git_executable`, its constant and its test. Its last caller was deleted earlier (`116e2c86`), so no protection is dropped. `tools/*.py` and `references/*.py` are 119 bytes smaller than in 16.13.8.

### Known limits
- After a gate stop and before the first verification, `observe` still accepts an in-flight row that repeats the stopped round; `resume` refuses it later.

## [16.13.8] - 2026-12-23

Interrupted native Claude writer waves can be resumed ([review v179](docs/audits/pragmatic-review-report-v179.md), [source](docs/audits/operator-findings-20261222-2111-native-writer-resume.md), [guide](docs/impl-guides/native-writer-resume-impl-guide-20261222-2140.md), [verification](docs/impl-guides/native-writer-resume-impl-guide-20261222-2140-verify-report-20261223-0115.md), [outcome](docs/audits/outcome-review-operator-findings-20261222-2111-native-writer-resume-20261223-0207.md), [decision](docs/audits/operator-decisions-20261222-2057-native-writer-resume.md)): two consumers each spent a repair cycle on a wave that a session restart had cut off.

### Added
- **`wave_driver.py resume <run-id>` (`OP-01`, `OP-02`)**: continues an interrupted native Claude wave under the dispatch it already reserved. It writes one new script that relaunches only the writers that never returned, each in its existing worktree with its declared model and effort, under fresh model evidence. Finished writers keep their results. It adds no ledger row, changes no run file and spends no repair cycle. It refuses a run that never launched, a wave whose writers all returned (a `FAILED` card included), another or superseded reservation, a changed brief, protocol, model or effort, a worktree on another HEAD, and any change outside the writer's files; each refusal names a route that works. A recently written transcript is a warning only: stop the original Workflow first.
- **Consumer-chain coverage (`OP-03`)**: an `interrupted-writer` cell runs the cut wave, the refused close, `resume` and the final close to `terminal` in both layouts with one cost row.

### Fixed
- **A second return can no longer hide a `FAILED` writer (v179 `CR-04`)**: `retain` ranked a native writer's returns as attempts and kept the last one. It now requires exactly one completed return per writer.
- **Refusals an interrupted wave meets no longer send it in a circle (v179 `CR-03`)**: `retain`, `prepare` and the expired launch script name `resume`, the close, or a repair, whichever applies.
- **One rule for a restarted writer (v179 `CR-01`, `CR-02`, `OP-04`)**: a started batch stays spent, but its unfinished native writers may continue under the same dispatch, and the clean-worktree condition of `references/runtime-execution.md` applies to a first start.

### Known limits
- `resume` refuses a writer whose only reply was a harness notice, such as a usage-limit message on its first turn (`IV-01`, low, open). The repair route still applies.
- Nothing detects a first writer that is still alive and never returns.

## [16.13.7] - 2026-12-22

Consumer hotfix release ([review v177](docs/audits/pragmatic-review-report-v177.md), [review v178](docs/audits/pragmatic-review-report-v178.md), [decision](docs/audits/operator-decisions-20261222-2040-v177-v178-landed.md)): two false refusals that left a consumer cycle no lawful step.

### Fixed
- **An arrow quoted as code is no longer refused as an HTML comment (v177 `CR-01`)**: `tools/context_packet.py::_document` searched the raw text for either comment delimiter, so a guide quoting ` --> ` in a code span was refused by `round_close.py ledger-init`, while `class_card_errors` requires that literal sweep in the card. The refusal now reads the comment tokens of the CommonMark parse. Real block, inline, table-cell and list-item comments are still refused.
- **A closing outcome may re-read an inline-landed IV of its own cycle (v178 `CR-01`)**: `tools/round_close.py::_replay_outcome_group` admitted an inline-repair ref only from the outcome's own root source, so a cycle that repaired an `IV-nn` inline and re-read its `landed` row, as `references/inline-repair.md` requires, could never `resume` to completion. `IV-` and `EFF-` refs of the cycle's own reports are now admitted; every lineage ref stays required, and other roots, foreign cycles and untrailered refs still refuse.

## [16.13.6] - 2026-12-22

Consumer hotfix release ([review](docs/audits/pragmatic-review-report-v176.md), [decision](docs/audits/operator-decisions-20261222-1754-v176-cr01-landed.md)): `finding_guard.py` reads a committed `not-read-recovery` report as history in every spelling of its Mode line.

### Fixed
- **Committed recovery reports without a list-marked Mode line (`CR-01`)**: `references/finding_guard.py::_parse_not_read_recovery` compared the whole line with `- **Mode:** not-read-recovery`, so a committed report that writes `**Mode:** not-read-recovery` never took the read-only branch, and every `check` and `open` in that repository refused with `Handoff Scope exact refs differ`. The match again accepts the optional list marker and backticks. A new recovery report is still refused as historical only, in every spelling. B-11 `OP-04` (16.12.87) aimed at the same report but its fixture used the list form.
- **Native CLI smoke test under Claude CLI 2.1.355**: `tests/test_terminal_bootstrap_sandbox.py` compares the last stderr line with the expected empty-input error, because the CLI now prints a sandbox credentials notice before it. The exit status and empty stdout are still asserted.

## [16.13.5] - 2026-12-22

Package B-21 hotfix delivery release ([source](docs/audits/operator-findings-20261221-2229-b21-claude-alias-envelope.md), [outcome review](docs/audits/outcome-review-operator-findings-20261221-2229-b21-claude-alias-envelope-20261222-0950.md)): Claude protected `launch-verify` and `launch-outcome` now dispatch Workflow `agent()` with the exact canonical model ID resolved in their envelope rather than the family alias (`opus`).

### Fixed
- **Canonical Claude model ID in protected `launch-verify` and `launch-outcome` dispatch (`OP-01`, `OP-02`, `CR-01`)**: `tools/wave_driver.py` (`launch_verify`, `launch_outcome`, `validate_verify_call`) now passes the envelope's resolved canonical model identifier (e.g. `claude-opus-5-6`) into `dispatch-calls.json` and `agent()` instead of the `--model` family alias (`opus`), eliminating the alias/envelope mismatch that blocked consumer cycles when a newer Claude release landed in the catalogue while keeping `--model` intake and admission checks unchanged (`+6/-7` lines in `tools/wave_driver.py`).

## [16.13.4] - 2026-12-21

Claude 5.6 calibration release (`c2aaf60b`): updates Plumbrule's Claude advisory calibration, default orchestrator launch pair (`subfloor-orchestrator-delegation`), and `/handover` launch template to **Opus 5.6** (`claude-opus-5-6`) and **Sonnet 5.6** (`claude-sonnet-5-6`), keeping Haiku at `claude-haiku-5-5`.

### Changed
- **Claude Opus 5.6 & Sonnet 5.6 calibration (`references/runtime-execution.md`, `handover/SKILL.md`, `references/implementation-report-authorship.md`)**: updated the dated advisory calibration (`measured 2026-12-21`), `Default orchestrator` (`claude-opus-5-6` at `high`), `/handover` start command (`claude --model claude-opus-5-6 --effort high`), and report-drafter note (`Sonnet 5.6 medium`). Subagents already resolved to `claude-opus-5-6` / `claude-sonnet-5-6` dynamically via `tools/claude_models.py`; coordinator sessions and handovers now default to `claude-opus-5-6` as well.
- **Retained pre-5.6 terminal-owner compatibility (`tools/terminal_owner.py`)**: added `("claude-opus-5-5", "xhigh")` to `_LEGACY_CLAUDE_FLOOR_PAIRS["default"]` so retained pre-5.6 `default`-profile terminal owners remain readable under the 5.6 floor.

## [16.13.3] - 2026-12-21

Package B-20 delivery release ([source](docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md), [outcome review](docs/audits/outcome-review-operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings-20261221-1336.md)) plus a background-shell `SIGINT` test-harness fix (`bd2f1527`): consumer-layout inline repair, one canonical guide-time reading reader enforced at commit time, and fast backgrounded `test_host_gate_lock` execution.

### Fixed
- **Consumer-layout Python test discovery and execution for inline repair (`OP-01`)**: `tools/gate_depth.py::discover_test_files`, `module_identifier`, and `test_reach` generalize Python test discovery to `test_*.py` / `*_test.py` anywhere in the repository (skipping hidden, virtualenv, build, and `node_modules` directories) with sibling-import reach outside top-level `tests/`. `tools/lifecycle_gate_dispatch.py::_run_test_file` runs reached non-`tests/` `TestCase` modules via `python3 -P -m unittest <name>` from their first non-package ancestor (avoiding stdlib `test` shadowing and sub-package discovery) and `__main__`-only scripts directly, while keeping `tests.*` on `concurrent_test_run.py` and failing closed on unrunnable tests or untested `.py` files (`TARGETED_GATE_SELECTS_NOTHING`).
- **Single canonical guide-time reading reader and commit-time enforcement (`OP-02`)**: `tools/report_preflight.py` is now the sole owner of `GUIDE_READING_BLOCK`, `GUIDE_READING_LEAD`, `GUIDE_READING_SHAPES`, `guide_readings`, and `unrecognised_reading_cards` (with `tools/wave_driver.py` and `tests/test_runtime_execution_contract.py` delegating to it). Supports bold-parenthetical leads (`**Read how** (qualifier):`) and closed backtick/tilde fenced code blocks, drops empty `manual — ` outputs, and enforces parseability prospectively in `references/finding_guard.py::_guide_reading_errors` for new guides in both toolkit and consumer repositories.
- **Backgrounded-shell `SIGINT` handling in `tests/test_host_gate_lock.py` (`bd2f1527`)**: `HostGateCase.setUp()` restores `signal.default_int_handler` (reinstating `SIG_IGN` on cleanup) when `SIGINT` is inherited as `SIG_IGN` from backgrounded POSIX shell jobs, preventing the three `SIGINT` tests from hanging until their 180 s timeouts.

## [16.13.2] - 2026-12-20

Package B-19 delivery release ([source](docs/audits/operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom.md), [outcome review](docs/audits/outcome-review-operator-findings-20261220-1240-b19-inline-repair-low-iv-planner-report-kit-headroom-20261220-1722.md)): pre-replan `inline-repair` gate, low-only IV planner rung, multi-wave signer gate evidence, and orchestration-code headroom recovery.

### Changed
- **Uniform two-slot `inline-repair` bound & pre-replan check (`OP-01`)**: `references/finding_guard.py::inline_repair_bound` now enforces one uniform two-slot rule — at most one named primary file (`<= 3` added and `<= 3` removed lines, which may itself be a test) plus at most one supplementary test file (`<= 3` removed lines, unlimited additions), with zero legacy flags or hardcoded commit boundaries. `references/goal-loop.md`, `references/inline-repair.md`, and `review-cycle/SKILL.md` explicitly check `inline-repair` before invoking `/impl-guide` on open IV/EFF findings.
- **Lighter planner rung for low-only IV replans (`OP-02`)**: `references/runtime-execution.md` and `references/judgment-routing.md` add `; standard/promoted for low-only IV replan` (`--variant standard`) on the `planning` row while keeping initial planning, medium/critical IV, EFF, and redesign replans on `high/promoted`.
- **Orchestration-code headroom recovered (`OP-04`)**: behaviour-preserving docstring compression in `tools/round_close.py` and `tools/round_evidence.py` lowers orchestration code from `4,403,618 B` to `4,383,254 B` (`36,746 B` under the `4,420,000 B` cap).

### Fixed
- **Multi-wave signer gate evidence (`OP-03`)**: `tools/report_kit.py::generate` automatically includes wave run directories derived from `--collection` inputs in wave order, fails closed on corrupted `launch-input.json`, and renders a deterministic `## Wave gate evidence` section in `signer-brief.md` from each wave's `close-round/handover.md` and gate logs.

## [16.13.1] - 2026-12-20

Patch release eliminating idle token burn in Claude Code `plumbrule-guardian` sessions (`00998e2d`).

### Changed
- **Zero-token idle wait for Claude Code guardians**: `RECEIVE_SECONDS` in `tools/guardian_host.py` increases from `300` s to `LIFETIME` (`86,400` s / 24 hours), and Claude Code guardians now launch `receive --wait` in the background (`run_in_background: true`) and end their turn (`references/guardian-mode.md` §4/§6), waking reactively on message arrival instead of waking Opus every 5 minutes on an empty inbox. Codex guardians keep their foreground receive loop unchanged.

## [16.13.0] - 2026-12-20

Run-wave readability, operator-directed minor release ([source](docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md), [outcome review](docs/audits/outcome-review-operator-findings-20261219-2310-rw-run-wave-readability-20261220-0308.md)): a cycle's stage table and run directory now show wave progress without inference, with no separate status file.

### Added
- **Wave-start stage row (`OP-01`)**: `wave_driver.py prepare` appends the guide's `**in flight** — wave k of n launched · dispatch `<dispatch>` · run `<run directory>`` row inside the existing planned-dispatch reservation commit (`inner_redispatch.admit`); `STAGE_STATUS_SHAPE` admits that suffix and `stage_row` admits in flight → in flight. A missing table, a refused row or a later round of a `done` guide is skipped and named in the JSON, never blocking.
- **Wave-end stage row (`OP-02`)**: a `close-round` that exits `ok` ends with a docs-only commit of the `… collected …` row; the handed `prepare` base names that commit. A failed close writes no row.
- **Per-agent report files (`OP-03`, `OP-04`)**: `prepare` creates `<run_dir>/reports/`; Claude writer briefs save their final workstream report to `reports/<agent-slug>.md` before returning, and the Codex wrapper (`workflow_codex.run`, the gone-wrapper branch and `rebind`) copies the published `.out` there. Both copies are non-authoritative: collect, close, readiness and verification never read them.

### Changed
- **Guardian delivery route**: `references/guardian-mode.md` §8.2 now runs any full toolkit `review-cycle` in a fresh dedicated tmux session, never inside the `plumbrule-guardian` session (`94c235f0`).

## [16.12.97] - 2026-12-19

Consolidated delivery release combining Package B-17 ([outcome review](docs/audits/outcome-review-operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress-20261219-1153.md)), RS run-state readability ([outcome review](docs/audits/outcome-review-operator-findings-20261219-1435-rs-run-state-readability-20261219-1704.md)), and Package B-18 subtractive simplification & deduplication ([outcome review](docs/audits/outcome-review-operator-findings-20261219-1725-b18-simplification-and-dedup-20261219-2002.md)).

### Added
- **Structured run-state registers (RS)**: `round_close.py ledger-init` and `observe` now record the effective `Round bound` (incorporating replayed budget amendments) in the iteration ledger's 13th column, enforce the closed `LEDGER_TERMINATORS` vocabulary from `references/review-cycle-phase-contract.py` on new ledger rows, and append a closing `Terminator` row to the paired stage table when a terminator other than `none` is recorded (`OP-03`, `OP-04`, `OP-05`).
- **Pre-verify stopped progress state (B-17 + B-18)**: `round_close.py progress` renders a pre-verify-stopped implementation report referenced by a later canonical `## RESUME-nn` `global-gate-resumption-v1` act as `stopped` rather than `running` / `"a verification is owed"`, sharing one canonical `## RESUME-nn` parser inside `tools/global_gate_resumption.py` (`B-17 OP-03`, deduplicated in `B-18 OP-03`).

### Changed
- **Guardian idle-wait window raised to 300 s (B-17)**: `RECEIVE_SECONDS` in `tools/guardian_host.py` increases from `30` to `300` seconds (10× fewer idle LLM wakeups while keeping the 1-second inbox arrival poll unchanged), aligned with `references/guardian-mode.md` (`B-17 OP-01`).
- **Self-evidenced Option A/B chain-shape exemption (B-17)**: `tests/test_consumer_chain_e2e.py::unshaped_consumer_reports` reads explicit Option A/B declarations (`**Chain shape:** option A` / `option B`) directly from pragmatic-review reports and removes the duplicate `NO_CHAIN_SHAPE_REPORTS` mirror (`B-17 OP-02`).
- **Signer brief & entering-EFF route clarity (RS)**: `tools/report_kit.py` aligns its wave gate exit-status wording with `start-impl/SKILL.md` and `tools/report_preflight.py`, and `round_close.py` `_entering_accounting` names the caller's exact `--outcome` / `--outcome-accounting` route on entering `EFF-nn` refusals (`RS OP-01`, `OP-02`).

### Fixed
- **Deleted obsolete Claude `permissionMode` allowlist in `guardian_host.py::_caller()` (B-18)**: Claude caller admission now checks `sessionId` and `cwd` directly and stores `permissionMode` only when present for the fail-closed `D8-A` cross-runtime `Claude -> Codex` guard, preventing bridge refusals when Claude CLI omits `permissionMode` from `user` rows (`B-18 OP-01`).
- **Canonicalized relative CLI paths in `wave_driver.py` (B-18)**: `_records_root` and `main` now `.resolve()` `--records-root` and `--message-file`, eliminating `COMMIT_MESSAGE_MISSING` failures inside writer worktrees (`B-18 OP-02`).
- **Explicit multi-`Source` replan guide refusal in `round_close.py` (B-18)**: `_replan_predecessor` now raises an explicit single-`Source` replan cause with an actionable `Next: /impl-guide ...` route instead of silently returning `None` and emitting an unrelated `Next: none` refusal (`B-18 OP-04`).

## [16.12.96] - 2026-12-19

Toolkit-repair hotfix for two consumer defects, reported by an `ab-test-diagnosis` review cycle on 16.12.95 through the guardian ([pragmatic review v173](docs/audits/pragmatic-review-report-v173.md), CR-01 and CR-02 ⚠️ med.). Closed `landed` by the operator's decisions G-459 and G-460 (`docs/audits/operator-decisions-20261219-1253-v173-landed.md`), delivery commit `ba1d9767`.

### Fixed
- **A writer that hands back its report is retained**: a Workflow writer that ends its turn with the harness's `SubagentHandback` tool, rather than a text reply, was never a completed transcript, so `wave_driver.py retain` refused the wave close with `WAVE_DRIVER_RETAIN: … found 0`, and the writer terminal receipt read it `blocked`. A non-error `tool_result` with `toolEndsTurn` that answers that call is now a completed final reply whose report is the final text. The duplicate predicate `protected_runtime_record._claude_returned` is deleted, so the receipt reads the one owner. A cut-off, error, foreign-tool or non-ending handback still reads incomplete (`#CR-01`).
- **The guardian bridge admits Claude `auto` callers**: `guardian_host.py` refused every Claude caller whose observed `permissionMode` was `auto` with `GUARDIAN_HOST_REFUSED: unrecognized Claude coordinates` (`#CR-02`).

### Changed
- **A fresh Claude guardian launches in its configured mode** (G-460): optional `guardian.permission_mode` in `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json`, `auto` or `bypassPermissions`, `auto` when omitted; it is never copied from the caller or narrowed to `default`. Any other value refuses the launch. Codex mappings (D8-A) are unchanged. `references/guardian-mode.md` §5, D8-A and the Safety boundary say so.

### Tests
- `CHAIN_MATRIX` gains the `handback-writer` shape in both layouts (`tests/test_handback_chain_e2e.py`): the with-run chain with its native writer handing back, through `close-round` retain to `terminal`, red without the fix with the consumer's exact refusal.

## [16.12.95] - 2026-12-18

Toolkit-repair hotfix for consumer defect R16, reported by the same `operating-system-brain` review cycle on 16.12.94 through the guardian ([pragmatic review v172](docs/audits/pragmatic-review-report-v172.md), CR-01 ⚠️ med.). Closed `landed` by the operator's decision G-458 (`docs/audits/operator-decisions-20261218-2138-v172-cr01-landed.md`), delivery commit `55589c29`.

### Fixed
- **A late same-turn item no longer makes a native Codex writer uncollectable**: `codex_native.binding_records` refused unless the child rollout's last `event_msg` was `task_complete`/`turn_aborted`. A writer that yields a long command and ends its turn first gets that command's `item_completed` appended after `task_complete` in the same turn, so `round_evidence.py collect` refused writer evidence that was otherwise sound. Completion is now the accepted turn's own terminal event; a missing terminal and a second turn still refuse (`#CR-01`).

### Known
- v172 carries a `NO_CHAIN_SHAPE` reason instead of a `CHAIN_MATRIX` cell, by operator decision (G-458) and `toolkit-repair` step 6 for a deleted false refusal; the consumer's shape is pinned by `test_a_late_same_turn_item_after_the_terminal_still_binds`.

## [16.12.94] - 2026-12-18

Toolkit-repair hotfix for consumer defect R15, reported by an `operating-system-brain` review cycle on 16.12.93 through the guardian ([pragmatic review v171](docs/audits/pragmatic-review-report-v171.md), CR-01 ⚠️ med.). Closed `landed` by the operator's decision G-457 (`docs/audits/operator-decisions-20261218-2002-v171-cr01-landed.md`), delivery commit `953cd041`.

### Fixed
- **`stage-row` records a round a pre-verify resumption opens**: `round_close.py stage-row` opened a guide's next delivery round only when the latest row's `impl-verify` was `done`, so a pre-verify Global-gate resumption's new implementation report (and a `## Superseded report` or `correct-head` successor) was refused as "already done", together with every later row of the guide, with `Next:` naming the refused command. A `done` implementation report no earlier row of the guide named now opens the next round, verified or not; report reuse and in-round backward moves still refuse. The `references/continuous-mode.md` R3 sentence is rewritten byte-neutrally (`#CR-01`).

### Known
- v171 carries a `NO_CHAIN_SHAPE` reason instead of a `CHAIN_MATRIX` cell, by operator decision (G-457) and `toolkit-repair` step 6 for a deleted false refusal; the consumer's shape is pinned by `test_a_pre_verify_resumption_opens_the_next_round_without_a_verification` and replayed on its copy.

## [16.12.93] - 2026-12-16

Package B-16 delivers all 3 operator findings (`OP-01`–`OP-03`), independently verified across three delivery rounds on calibrated `gpt-6.3-astra:high` and confirmed with 3/3 achieved outcomes (`0` `EFF`) in closing outcome review (`docs/audits/operator-findings-20261216-1110-b16-brain-memory-vault-mcp-and-hygiene.md`, terminal ledger `4da3b273`), plus a macOS symlink-path canonicalization fix in `claude-session-post-write.sh` verified across the full 7,466-test integration gate (`43ad36c2`). Orchestration code size is unchanged (`4,376,848 B / 4,420,000 B`).

### Added

- Explicit `brain_vault_http` Streamable HTTP MCP profile (`brain-vault`) in `brain-memory/setup/` (`profile.py`, `setup.sh --profile brain_vault_http --brain-vault-url ...`, `doctor.sh --network` read-only JSON-RPC probe) supporting localhost HTTP and Tailscale HTTPS for Claude Code and Codex while preserving legacy `local_stdio` / `remote_ssh` (`openclaw_memory`) profiles (`#OP-01`).
- Managed fail-open Claude `PostToolUse` hook (`brain-memory/setup/templates/claude-session-post-write.sh`) scoped strictly to `<vault_root>/AI/Sessions/*.md` (canonicalizing parent directory via `pwd -P` for macOS symlinks), running `doctor.sh --session-quality --note` on `Write`/`Edit` and returning `additionalContext` on `FAIL`, plus a Codex post-write validation reminder without loosening `ALLOWED_STATES` (`#OP-02`).
- Deterministic frontmatter-only Phase 1 `refresh-index` subcommand in `brain-memory/setup/session_quality.py` and `doctor.sh --refresh-index [--if-stale] [--dry-run]`, rebuilding `AI/Sessions/__index.md` atomically and surfacing malformed YAML under `## Nieprzypisane`, wired into `memory-curate/SKILL.md` (`#OP-03`).

### Changed

- Updated `brain-memory/SKILL.md`, managed pointer blocks in `setup.sh`, and both `SessionStart` hook templates to direct agents to `brain-vault` as the primary semantic memory MCP while keeping `openclaw_memory` documented as legacy/optional (`#OP-01`).

## [16.12.92] - 2026-12-15

Package B-15 delivers all 5 operator findings (`OP-01`–`OP-05`), independently verified across two delivery rounds on calibrated `gpt-6.3-astra:high` and confirmed with 5/5 achieved outcomes (`0` `EFF`) in closing outcome review (`docs/audits/operator-findings-20261214-2335-b15-gate-command-writer-report-and-headroom.md`, terminal ledger `62ca4b01`), combined with the `tools/guardian_host.py::_host` fix for live Claude Code semver `pane_current_command` titles. Net production diff is subtractive (`-1,478` lines across 42 files; orchestration code `~4,376,700 B / 4,420,000 B`, reclaiming `~43 KB` headroom).

### Added

- Shared fail-closed `--gate-command` shell-operator validator (`WAVE_DRIVER_GATE_COMMAND` in `tools/wave_driver.py`, `CODEX_WAVE_GATE_COMMAND` in `tools/codex_wave.py`) refusing bare `&&`, `||`, `;`, `|`, `>`, `2>&1`, and related operators unless explicitly wrapped in `sh -c` / `bash -c` (`#OP-01`).
- Structured workstream-report gate (`WAVE_DRIVER_WRITER_REPORT`, reusing `workflow_codex._executor_report_lines`) for native Claude Workflow writers with snapshot-atomic transcript retention before `close-round` commits (`#OP-02`).
- `no-manual-verifier-uplift` guidance in `references/runtime-execution.md` so Codex orchestrators let `tools/protected_codex.py::protected_pair` select the calibrated `gpt-6.3-astra:high` verifier floor instead of manually forcing `--effort xhigh` (`#OP-04`).

### Changed

- Removed the contradictory pre-`prepare` `"once per agent"` reservation step 4 from the numbered pre-close sequence in `references/execution-cost-controls.md` (`#OP-03`).
- Reclaimed `~43 KB` of orchestration code headroom across `tools/` and `references/*.py` while keeping `ORCHESTRATION_CODE_CAP_BYTES = 4_420_000` unchanged (`#OP-05`).

### Fixed

- Resolved `runtime` from the `PLUMBRULE_GUARDIAN` tmux marker prefix and accepted Claude Code's semver `pane_current_command` title (e.g. `2.1.339`) in `tools/guardian_host.py::_host` while continuing to refuse shell fallbacks (`sh`/`zsh`), fixing `GUARDIAN_HOST_REFUSED: guardian collision` on live Claude guardians.

## [16.12.91] - 2026-12-15

### Fixed

- Retained the latest observed `permissionMode` across trailing `tool_result` `user` rows in `tools/guardian_host.py::_caller`, fixing `GUARDIAN_HOST_REFUSED: coordinates unobservable` on every non-first Claude Code tool call (`gh-login`, `gh-owner`, `send ... report`) introduced in `16.12.90` (`OP-02`), with a regression test in `tests/test_guardian_host.py`.

## [16.12.90] - 2026-12-14

Package B-14 delivers all 3 operator findings (`OP-01`–`OP-03`), independently verified across five delivery rounds and confirmed with 3/3 achieved outcomes (`0` `EFF`) in closing outcome review (`docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md`, terminal ledger `c7f5f3ee`). Full local gate passes 7,434 tests across 195 modules (`SKILL.md` max `47,484 B / 48,000 B`; orchestration code `4,414,199 B / 4,420,000 B`).

### Added

- Lease-local SwiftPM/Xcode managed probe environment (`TMPDIR`, `CLANG_MODULE_CACHE_PATH`, `SWIFTPM_MODULECACHE_OVERRIDE`, `XDG_CACHE_HOME`), `--disable-sandbox` / `--scratch-path` / `-derivedDataPath` wiring, and explicit `swift-tool-write-refused` / SDK / UI harness diagnostics in `tools/probe_runner.py`, `references/scratch_workspace.py`, and `references/managed-probe-worktrees.md` (`#OP-01`).
- Single host guardian (`single-host-guardian`, session `plumbrule-guardian`) serving both Claude Code and Codex through an isolated local inbox (`dir_fd`, `O_NOFOLLOW`, `0o600`, `flock`, atomic `os.replace`, inode seal) plus attach-only `report` mode for `danger-full-access` Codex sessions in `tools/guardian_host.py`, `tools/guardian_register.py`, and `references/guardian-mode.md` (`#OP-02`).
- Tracked mode-`160000` gitlink materialization (with or without `.gitmodules`) via `--gate-overlay` across both `tools/wave_driver.py` and `tools/codex_wave.py` (`GateGitlink`, `gate_gitlink_dirt`, detached integration) plus `--check-gitlink` in `tools/round_evidence.py` (`git --literal-pathspecs status --porcelain=v1 -z --untracked-files=all --ignore-submodules=none`) so exit-zero gate writes inside materialized gitlinks are refused regardless of `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_COUNT`, or `GIT_CONFIG_PARAMETERS` (`#OP-03`).

## [16.12.89] - 2026-12-14

Package B-13 delivers all 7 operator findings (`OP-01`–`OP-07`) plus closes `B-12#OP-08`, independently verified across five delivery rounds and confirmed with 7/7 achieved outcomes (`0` `EFF`) in closing outcome review (`docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md`, terminal ledger `16cd9b46`), merged with the P0 installed `bin/codex` fork-bomb recursion guard (`bf571fe7`). Net production diff is subtractive (`-19` lines across 38 files; orchestration code `4,365,701 B / 4,420,000 B`).

### Added

- Weighted CPU-aware `N`-slot FIFO `flock` pool (`light=1`, `medium=2`, `heavy=all`) in `tools/host_gate_lock.py` with `PLUMBRULE_HOST_GATE_SLOTS` override (`#OP-03`).
- Pre-verification `GLOBAL_GATE` (`SAME_HEAD_GATE_REFUSED`, `phase_at_stop: verify`) resumption inside the existing `tools/global_gate_resumption.py` resumption act (`len(KINDS) == 3`) (`#OP-02`).
- Deterministic `SANDBOX_READ_EPERM: <repo-relative-path>` worker preflight sentinel verified by `_coordinator_can_read` in `tools/wave_driver.py` (`#OP-04`, closing `B-12#OP-08`).
- Explicit default orchestrators (`subfloor-orchestrator-delegation`: Claude Code `claude-opus-5-5:high`, Codex `gpt-6.2-sol:high`), `high-tier-discipline`, and `compact-orchestrator-stdout` in `references/runtime-execution.md` and `references/execution-cost-controls.md` (`#OP-06`, `ORCH-01`).
- Unified convergence rules (`structured-over-heuristics` and `repair-verify-focus`) in `references/review-lifecycle.md` with pointers in `operator-brief`, `impl-guide`, and `impl-verify` (`#OP-07`).

### Changed

- Restored `Opus 5.5` (`claude-opus-5-5`: `high` default → `xhigh` promoted and planning; `standard` promoted `Sonnet 5.5 high` → `Opus 5.5 high`; `Fable 5.2` operator-override only) in `references/runtime-execution.md` after live telemetry showed `Fable 5.2`'s 2.5× cache-read rate exhausting 5-hour quotas in multi-step agent loops (`ORCH-02`, `#OP-06`).
- Propagated `--budget-amendment` across `tools/round_close.py repair-preflight`, `tools/terminal_owner.py`, `tools/wave_driver.py launch-outcome`, and remaining cycle-state replay call sites (`#OP-01`, R4/R5 IV closures).
- Defaulted `round_evidence.py gate-run --python` to `sys.executable` when omitted and added early `bind` refusal on empty interpreter records (`#OP-06`).
- Deleted B-12 `OP-04`'s ~180-line CLI flag parser in `tools/host_gate_lock.py`, B-12 `OP-08`'s ~955-line AST/POSIX-bitmask/traceback parser in `tools/wave_driver.py`/`tools/inner_redispatch.py`, and B-11's hardcoded `git show <sha>` historical floor replay in `tools/terminal_owner.py` (`#OP-03`, `#OP-04`, `#OP-05`).

### Fixed

- Admitted proven resolution of already-admitted below-floor IVs in `references/review-cycle-phase-contract.py::_accept_verification` (`#OP-01`).
- Prevented recursive fork-bomb when `~/.local/share/plumbrule/bin` is on `PATH` by excluding installed wrapper paths and adding `_PLUMBRULE_CODEX_VERSION_PROBE` recursion guard in `tools/launch_preconditions.py` (`bf571fe7`).

## [16.12.88] - 2026-12-13

Package B-12 delivers 8 of 9 operator findings (`OP-01`–`OP-07`, `OP-09`) independently verified across five delivery rounds (`docs/audits/operator-findings-20261213-0945-b12-ai-review-concurrency-and-cycle-fixes.md`, latest verification `docs/impl-guides/b12-impl-guide-20261213-1012-verify-report-20261213-1838.md`). `OP-08` remains open and is intentionally re-scoped to Package B-13 for a simpler deterministic sentinel protocol replacing the free-text diagnostic parser.

### Added

- Operator-approved cycle budget amendments (`--budget-amendment <path>`) in `tools/round_close.py` (`observe` and `resume`), allowing committed decision records to extend `round_bound` and `stall_window` without mutating immutable `Goal doc` files (`#OP-03`).
- FIFO ticket queueing (`_queued`) and `heavy`/`light` workload classification in `tools/host_gate_lock.py` (`#OP-04`).
- Deepened AI/prompt/skill review checklists across Areas 18–24 (including independent auditor-pattern checks) and adaptive `C5a` / `C5b` reviewer splitting for prompt-heavy repositories (`#OP-05`, `#OP-06`).
- Worker read-access preflight (`WORKER_READ_PREFLIGHT`) and coordinator readability check (`_coordinator_can_read`) in `tools/wave_driver.py` (`#OP-08`, partial — simplified in B-13).

### Changed

- Re-based `ORCHESTRATION_CODE_CAP_BYTES` in `tools/skill_payload_budget.py` from `4_324_000` to `4_420_000` while keeping `SKILL.md` `TARGET_BYTES = 48_000` and `HARD_CAP_BYTES = 50_000` unchanged (`#OP-01`).
- Added the `behavior-over-meta-iv` severity boundary and explicit selective-repair IV-closure rules to `impl-verify/SKILL.md` (`#OP-07`).
- Removed the leaked package label from `same-head-gate-before-verify`, surfaced Swift probe error reasons directly in `tools/probe_runner.py`, and pointed replan-attempt refusals in `tools/round_close.py` to `round_gaps` / `merge_collections` (`#OP-09`).

### Fixed

- Replaced substring stripping with token-level regex substitution in `references/finding_guard.py::_naming_mentions` so card IDs like `IMPL-2` no longer corrupt `IMPL-20` (`#OP-02`).

### Known

- `OP-08` stays open (to be replaced with a deterministic `SANDBOX_READ_EPERM` sentinel in B-13).
- `tools/round_close.py repair-preflight` does not yet accept `--budget-amendment` (fixed in B-13).

### Verification

7,333 tests across 193 modules and all 11 local quality stages pass at release.

## [16.12.87] - 2026-12-13

B11 closes all eight operator findings after three delivery rounds. The [closing review](https://github.com/mkoslacz/claude-skills/blob/v16.12.87/docs/audits/outcome-review-operator-findings-20261212-2030-b11-pareto-routing-and-codex-ergonomics-20261213-0337.md) confirms all eight expected effects. No follow-up effect finding remains.

### Added

- Managed probes accept `swift test`, `xcrun swift test` and XCTest runs through `xcrun xcodebuild test`. Collection and failure checks use individual test identities. Build summaries alone do not count as tests.
- `python3 tools/report_kit.py signer-decisions` generates the decisions input from the exact implementation draft.

### Changed

- Codex and Claude dispatch now select explicit model and effort pairs by role. Codex uses Terra, Sol and Astra with a bounded retry path. Claude uses Haiku, Sonnet and Fable. Automatic routing excludes Codex persistent effort and Claude xhigh and max.
- Protected verification binds host gate evidence to the exact commit after report and stage publication. Clean, merged writer worktrees are removed after the final capture.
- Heuristic cards declare supported shapes, exclusions and negative controls. Verification distinguishes those commitments from exploratory examples.
- When closing a round in a foreign repository, supply its own `--gate-command`. An omitted command is refused before cloning.

### Fixed

- Read-only verifier shells can identify Python without a writable temporary directory. Report assembly treats padded and unpadded card IDs consistently.
- The lifecycle guard reads previously committed recovery reports while rejecting new reports in the retired format. Review facts classify scripts starting with `verify_` or `verify-` as tests.

### Verification

The last independent delivery check passed 7,267 tests across 193 modules and all 11 local quality stages. Swift coverage uses controlled XCTest fixtures. The [delivery ledger](https://github.com/mkoslacz/claude-skills/blob/v16.12.87/docs/impl-guides/review-cycle-delivery-20261212-2057-ledger-20261213-0342.md) records the three rounds and their evidence.

## [16.12.86] - 2026-12-12

Toolkit-repair hotfix for consumer defect R14, reported by the cheatboard-btt-hint-inline cycle on 16.12.85 ([pragmatic review v170](docs/audits/pragmatic-review-report-v170.md), CR-01 ⚠️ med.). Closed `landed` by the operator's decision G-456 (`docs/audits/operator-decisions-20261212-0918-v170-cr01-landed.md`), delivery commit `8dc4a085`.

### Fixed
- **Cycle membership reads card `**Source:**` refs, never prose mentions**: `round_close.py resume` and `progress` built `cycle_membership`'s sources from every report path a guide's text named, so an EFF guide naming a sibling cycle's `EFF-01` to keep it out of scope made it the cycle's own, and `resume` refused its entering accounting ("Next: none — report it"). Both sites now use `cited_source_reports` (the guard's own card `**Source:**` parse) plus the cycle's roots (resume: package roots; progress: the Goal doc's `**Source reports:**`); a cycle-own entering EFF still refuses (`#CR-01`).
- **`CLAUDE.md` names the routing-retry rung without model IDs**, so `test_top_level_entrypoints_are_neutral_pointers_not_routing_tables` is green again (red on `main` since the 16.12.85 wrap-up).

### Known
- v170 carries a `NO_CHAIN_SHAPE` reason instead of a `CHAIN_MATRIX` cell, by operator decision (G-456); the consumer's shape is covered by the resume regression test and the pre-release replay on its copy.
- No test isolates the Goal-roots half of the progress change; the consumer replay shows it (`open — this cycle` 3/5 → 2/4).

## [16.12.85] - 2026-12-11

Package B-10 — performance hotspots in the review facts packet, subject-bundled review clusters, a planner pre-flight packet, `long-pole-first` packing, a scoped integrator revert probe, identical negative-control refusal, a default `launch-outcome` target with compact gate output, and the `exhaust-all-defects` verifier rule — delivered through one bounded Review Cycle with Codex writers under executor act X-13 (`gpt-6-luna`, one calibrated retry on `gpt-6.2-sol`). Rounds 1–2 verified IMPL-2..IMPL-8; IMPL-1 stayed `partial` through rounds 3 and 4 and the cycle ended BLOCKED on its stall terminator (terminal ledger `83ac3b99`). On the operator's decisions (`docs/audits/operator-decisions-20261211-0800-b10-closure.md`, G-452..G-455) OP-01 was `discharged`, IV-03..IV-06 `landed` and IV-02 `rejected`; no B-10 ref remains open.

### Added
- **`perf_hotspots`** in the `tools/review_facts.py` facts packet, from the new stdlib-only `tools/review_perf_facts.py` (≤ 12,000 B): `loop_io`, `nested_loops`, `serial_external_loops` and `wrappers` over Python (AST) and JS/TS, Swift, Dart, Go and Rust (lexical brace scan), capped worst-first with totals; `review_facts.py` is de-golfed to readable names within 16,000 B (`#OP-01`).
- **`tools/plan_facts.py`**: one deterministic `files`/`test_reach`/`budgets`/`test_classes` pre-flight packet that `impl-guide` Step 1 runs before any file read (`#OP-03`).
- **`exhaust-all-defects`** in `impl-verify/SKILL.md` Step 2 for `partial` and `failed` cards (`#OP-08`).

### Changed
- **Review clusters re-bundled by subject** (`C1` 1, 2, 3, 9, 16; `C2` 5, 7, 8, 14, 15; `C3` 4, 6, 17; `C4` 10–13; `C5` 18–24); Area 6 reads `perf_hotspots`, and the three code reviews route the facts packet per cluster (`#OP-02`).
- **`long-pole-first`** in `impl-guide` Step 4 and one `Critical path` line per round and terminator in `review-cycle` (`#OP-04`).
- **Integrator brief** carries a scoped `revert-probe` recorded as a `control` row that `cleared()` never counts (`#OP-05`).
- **A newly authored negative control identical to its value at emission** is refused by `draft_errors` and `finding_guard.py check`; committed history is exempt (`#OP-06`).
- **`launch-outcome`** defaults and provisions `--target` outside the repository; green `lifecycle_gate_dispatch.py --execute` runs print one summary line per gate while a red run replays every captured failure byte (`#OP-07`).

### Fixed
- **Tier honouring** rechecks a calibrated routing retry against the cards its launch carried, not the plan agent's whole card list, so a retry of one card of a multi-card agent is no longer refused at `close:honouring`.

### Known
- `perf_hotspots` is a heuristic candidate list: lexical shapes recorded in `…-verify-report-20261211-0419.md` (for example a Rust `impl Trait for Type` read as a loop) remain accepted limits (G-452).
- `report_preflight`'s literal readers still raise `TypeError` on a hand-written literal with an unhashable key (IV-02, rejected under G-453).
- A gate timeout no longer replays the earlier gates' green summaries (G-454).
- Orchestration code is 4,314,060 B against the 4,324,000 B cap; the `review` family is at 190,217 B against 214,000 B; the largest skill is `impl-verify/SKILL.md` at 46,410 B. The round-4 full gate ran 7,214 tests.

## [16.12.84] - 2026-12-10

Package B-9 — orchestration-code and `review`-window headroom, `review_facts` import cycles, root-cause review clusters, EFF subset preflight, and `close-round` / `report-kit` ergonomics — delivered through one bounded Review Cycle with Codex `gpt-6-luna` writers for every card (executor act X-12): round 1 verified IMPL-1, IMPL-2 and IMPL-4..IMPL-8 (`f5da0f09`); IMPL-3 stayed `partial` through rounds 2 and 3 and the cycle ended BLOCKED on its stall terminator (terminal `fd1049e8`). On the operator's walkthrough answer `D1-A`, Package B-9b carried OP-03 and IV-01 in one card to `cycle_complete` in 1 of 5 rounds (verification `ad2feea2`, IMPL-1 verified, closing B-9b OP-01, B-9 OP-03 and IV-01; closing outcome `4edfb0de`, OP-01 achieved; terminal `d3086874`). Verified on the full published local quality gate (7126/7126 tests across 192 modules, coverage floors, guard, payload budget, ruff, mypy, shellcheck).

### Added
- **`import_cycles`** in the `tools/review_facts.py` facts packet: sorted strongly connected components over tracked files. Python edges resolve by dotted path, a bare name by its stem in the importer's directory, else by the unique tracked stem; standard-library, third-party, unresolvable and ambiguous imports add no edge, and a dotted absolute name that names no tracked file never falls back to a stem guess (a `src/`-layout dotted import is therefore unresolved). JS/TS/Swift/Dart edges come from relative or path-like specifiers, Go from grouped and single imports, Rust from `mod` declarations. The file stays standard-library-only at 11,973 B under its 12,000 B bound, with `OUTLIER_CAP` and `SORT_COLUMNS` named (`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03`, `docs/audits/operator-findings-20261210-1600-b9b-import-cycles-dotted-names.md#OP-01`).
- **`## Root-cause clusters`** in `extended-code-review` and `redo-code-review`, `import_cycles` routed to cluster C1, and the `context_packet.py full-prefix` read from a saved file (`#OP-04`).
- **`report_kit.verify_collections_cover_runs`**: `report-kit generate` refuses a run directory whose declared or required-reading cards no passed collection covers (`#OP-07`).

### Changed
- **Headroom reclaimed**: historical comments and docstrings in `references/finding_guard.py`, `tools/round_close.py`, `tools/probe_runner.py` and `tools/skill_payload_budget.py` compacted with the AST unchanged (orchestration code 4,321,559 → 4,286,397 B under the unchanged 4,324,000 B cap, `#OP-01`); non-normative prose trimmed from the `redo-code-review` mandatory path (`review` family 194,524 → 188,939 B under the unchanged 214,000 B ceiling, `#OP-02`).
- **Negative-control key coverage** accepts a strict subset of emission keys when the rest are named `unreached`, and refuses an empty `unreached: {}` prospectively (`#OP-05`).
- **`close-round --final`'s `## Post-close sequence`** now continues past `launch-verify`: the verification commit, `observe`/`resume`, and `launch-outcome` (`#OP-06`).
- **Writer checks** give each worktree its own external `TMPDIR` subdirectory, and the integrator brief states the `REMEASUREMENT=PASS` `test`-row clause (`#OP-08`).

### Known
- Orchestration code is 4,286,397 B against the 4,324,000 B cap; the review context family is at 188,939 B against its 214,000 B ceiling; the largest skill is `impl-verify/SKILL.md` at 46,173 B.
- The full gate ran 7,126 tests in 456.8 s.
- `CLAUDE.md`'s Gotchas still say `writer_checks.py` puts `TMPDIR` inside the writer's worktree, which `#OP-08` made stale.

## [16.12.83] - 2026-12-10

Package B-8 — Codex Luna sandbox fixes and Review Cycle repairs — delivered through one bounded Review Cycle with Codex `gpt-6-luna` writers for every economy and standard card (executor act X-11) to `cycle_complete` in 2 of 5 rounds (round 1 verification `d00475d1`, IMPL-1..IMPL-7 verified, emitting the low `IV-01`..`IV-03`; the target-IV replan's verification `aa85022a` closed all three; closing outcome `80314cc3`, OP-01..OP-03 and OP-05..OP-07 achieved; `EFF-01` on OP-04's defective source reading closed by the operator decision `a850ea87`; terminal ledger `e3a1ae18`). Verified on the full published local quality gate (7091/7091 tests across 192 modules, coverage floors, guard, payload budget, ruff, mypy, shellcheck).

### Changed
- **Delegated writers and sandbox refusals**: a check the Codex sandbox refuses (in-repo `TMPDIR`, headless browser, loopback socket, refused command substitution) is reported under `Pending integration checks` for the integrator instead of `IMPL-n: FAILED`; the `fix` stage is skipped after a clean `REMEASUREMENT=PASS`, and a clean integrator clears `_delegated_unfixed_failed_cards` (`docs/audits/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes.md#OP-01`).
- **`tools/writer_checks.py`** prefers a writable `TMPDIR` outside the writer's worktree and falls back to the in-worktree scratch only when none is writable (`#OP-02`).
- **`negative_control_key_coverage_defects`** lives in `tools/report_preflight.py` and is enforced prospectively by `draft_errors` and `finding_guard.py check`; committed reports stay admitted (`#OP-03`).
- **Retained evidence**: `_RETAINED_EVIDENCE_PATH` admits a bounded root `docs/(plumbrule/)cycle-state/evidence/<name>.json`, so an outcome-accounting file is planned `retained-evidence` rather than `executable`; nested paths keep their meaning (`#OP-04`).
- **`launch-verify` without `--target`** uses `wave_driver.default_verify_target(root, out)`: inside `--out` when that lies outside the repository, else `~/.local/share/plumbrule/verify/`, never in the system temporary directory, where delegated run directories are refused (`#OP-05`, IV-01 of the round-1 verification).
- **`tools/review_facts.py`** reads plural layer names (`services`, `models`, `domains`) and sorts and caps `readability_outliers` at 50 with `readability_outliers_total` (`#OP-06`).
- **Claude `economy` calibration** in `references/runtime-execution.md` is Haiku 5.5 at `high` (`#OP-07`).

### Known
- Orchestration code is 4,321,559 B against the 4,324,000 B cap (2,441 B headroom); the review context family is at 194,524 B against its 214,000 B ceiling.
- The full gate ran 7,091 tests in 420.9 s.

## [16.12.82] - 2026-12-09

Package B-7 — code-review blind spots and Review Cycle fixes — delivered through one bounded Review Cycle to `cycle_complete` in 2 of 5 rounds (round 1 verification `e03bcfb0`, IMPL-1..IMPL-10 verified, emitting the low `IV-01`/`IV-02` in `tools/review_facts.py`; the target-IV replan's verification `9a156821` closed both; closing outcome `8e56835c`, OP-01..OP-10 achieved, no EFF; terminal ledger `32ae4629`). Verified on the full published local quality gate (7053/7053 tests across 192 modules, coverage floors, guard, payload budget, ruff, mypy, shellcheck).

### Added
- **`tools/review_facts.py --root <repo>`**: a stateless, read-only, standard-library-only facts packet (10,612 B) for full code reviews — `layout`, `file_sizes`, `naming_smells`, `readability_outliers`, `layer_imports`, `conditional_and_scripts` and `module_test_map` — over the current tree only, with its review limits named as module constants and suffixes read lowercased (`docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-03`).
- **Layout census**: lifecycle-document prefixes stay out, and a ten-file leaf directory named like `core`, `common`, `utils` or `misc` is flagged `catch-all`; `SIZE_TRIGGER_FILES = 15` and the `{"flat": [...]}` shape are unchanged (`#OP-02`).
- **`references/execution-cost-controls.md` `## Planner pre-flight checks`**, and a complete `## Pre-close sequence` (facts JSON, identity-only `package-preflight` before `ledger-init`, `--collection`, `--outcome-accounting`, `--target-subset`) (`#OP-10`).

### Changed
- **`tools/review_evidence.py`** measures `.swift`, `.kt`, `.kts`, `.dart`, `.m`, `.mm`, `.cs`, `.scala`, `.ex`, `.exs`, `.bash` and `.zsh`, and reads a leading `#` as a comment in the shell and Elixir files (`#OP-01`).
- **Review checklists**: `references/review-areas.md`, `references/canonical-layout.md` and `references/finding-class.md` carry the nesting, zero-test, whole-repo coverage, catch-all and open-class-sweep rules; `extended-code-review` and `redo-code-review` run the facts packet once in preparation, `redo-code-review` keeping its zero-prior-audit isolation (`#OP-04`, `#OP-05`).
- **Proxy readings are enforced prospectively**: `proxy_reading_reasons`, `proxy_declaration_defect` and `proxy_reading_defects` live once in `tools/report_preflight.py`; `draft_errors` and `finding_guard.py check` refuse an undeclared proxy in a new report, and every report active at `HEAD` stays admitted (`#OP-06`).
- **Dispatch holders are cycle-scoped**: `attempt_identity.dispatch_holders(runs, dispatch, record=)` ignores another cycle's runs (record-free callers unchanged), and a sibling's retain refusal in `close-round --with-run` names `close-round` with repeated `--workflow-dir` (`#OP-07`).
- **`gate_depth.test_reach`**: `new` is `default` intersected with `tests/artifact_layout.py`'s `LANE` when declared, so a non-final `close-round` `reach-new` no longer selects modules outside the lane; a layout declaring only `NOT_IN_LANE` keeps the subtraction (`#OP-08`).
- **`workflow_codex.py`**: `run_wave` renders native writers with the model evidence captured at render, and `collect` refuses a non-object spec with `ValueError` (`#OP-09`).

### Known
- The review context family is at 194,527 B against its 214,000 B ceiling, and the re-record test's 18 B reaches the 194,545 B headroom bound, so the next byte on a review mandatory path needs a matching cut.
- `review_facts.py --root .` prints about 346 KB on this repository, almost all `readability_outliers`; whether to bound that section or route sections per review cluster is an open operator decision.
- The full gate ran 7,053 tests in 435.7 s; orchestration code is 4,314,328 B against the 4,324,000 B cap.

## [16.12.81] - 2026-12-09

Package B-6 — a deterministic Python runner for Claude→Codex delegated waves (Path A), replacing the `claude-haiku-5-5` `launcher` waiter stage that failed to deliver `CODEX-EXIT=0` in 53 of 189 measured launcher turns — delivered through one bounded Review Cycle to `cycle_complete` in 1 of 5 rounds (verification `0d66ad7b`, IMPL-1..IMPL-4 verified; closing outcome `db2e1b19`, OP-01, OP-02, OP-04 achieved; `EFF-01` on OP-03's defective source reading closed by the operator decision `2716c97e`; terminal ledger `a1808ea5`). Verified on the full published local quality gate (6976/6976 tests across 191 modules, coverage floors, quality gates OK).

### Added
- **`workflow_codex.py run-wave --run-dir <run_dir>`**: starts every unstarted executor wrapper concurrently through `launch_wrapper`, waits in Python, publishes `CODEX-EXIT=NOT-COMPLETED` for a dead wrapper, validates each receipt through `_published` and `completed`, classifies it `ready`, `no_delivery` or `failed` (with a `rebind` hint), and renders `launch.workflow.js` for the ready `[integrator, fix]` pipelines with `initial_executor_failures`; idempotent, never relaunches a started executor, refreshes the script after `rebind` (`docs/audits/operator-findings-20261209-1147-b6-deterministic-luna-delegation.md#OP-01`).
- **`DIRECT_STAGE_ROLES = ("integrator", "fix")` and `"runner": "direct"`**: newly prepared executor specs carry the runner marker, `stages(..., include_launcher=False)` is the default, and no `<prefix>.launcher.md` is written (`#OP-01`).
- **Pre-run guard**: `wave_driver.py prepare` writes a `launch.workflow.js` that throws `DELEGATED_EXECUTOR_NOT_RUN`, naming the exact `run-wave` command, until the runner overwrites it, and returns `executor_runner`; native-only waves are unchanged (`#OP-01`).
- **`tests/test_direct_runner_e2e.py`**: the direct runner through the real CLI chain (concurrent workstreams, idempotent re-run, `rebind`, `DELEGATED_NO_DELIVERY`, all-measure-only, `fix` on executor failure and on `REMEASUREMENT=FAIL`, a tampered `.done`, a missing or wrong-session `integrator` transcript), in both artifact layouts (`#OP-04`).

### Changed
- **Disk-direct handoff**: `collect` validates a direct-runner receipt from `<prefix>.out` and `<prefix>.done` without `.launcher-return.txt`, `_close_agent` records `"launcher_model": "direct-runner"`, and `validate_stages` admits exactly the shape the spec's `runner` declares; a historical run still closes only with its verbatim relay (`#OP-02`).
- **Two-stage admission**: `wave_driver.py retain`, `delegated_routing.stage_due` and `executor_choice_proof` (session read from `executor.integrator.jsonl`), and `tier_honouring` admit a direct-runner wave fail-closed, refusing a missing due `integrator` record or a mismatched session, while every historical three-stage requirement on `executor.launcher.jsonl` stays (`#OP-03`).
- **`resume_workflow`** reads the stage shape its run retained and defaults to that run's first stage (`#OP-01`).
- **Runtime contract**: `references/runtime-execution.md` and `references/implementation-report-authorship.md` document `run-wave` (run as a background shell command), the guard, the disk-direct handoff, `integrator`-anchored provenance and the kept historical reads (`#OP-04`).

### Known
- OP-03's source `Read how` passes keyword-only arguments positionally and names the unregistered runtime `codex-app-server`, so it cannot print its target; the operator accepted IMPL-3's corrected reading (`True EXECUTOR_INVOCATION_MISMATCH True`) in `docs/audits/operator-decisions-20261209-1531-b6-eff01-rejected.md`.
- A non-final `close-round`'s `reach-new` step selects 13 modules that are red under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` at the planning base too, and `--skip reach-new` is refused; candidate for `toolkit-repair`.
- The full gate ran 6,976 tests in 424.0 s; orchestration code is 4,288,783 B against the 4,324,000 B cap.

## [16.12.80] - 2026-12-09

Packages B-4 and B-5 — Review Cycle coordinator speedup and code-review quality (B-4), then the Guardian `v168`/`v169` repairs, the staged-gate guide-reader restoration and the Guardian triage policy (B-5) — each delivered through one bounded Review Cycle to `cycle_complete`: B-4 in 3 of 5 rounds (closing outcome `05770fe9`, OP-01..OP-05 achieved, no EFF; terminal ledger `1f28aa78`), B-5 in 1 of 5 rounds (closing outcome `7cd51765`, OP-01..OP-05 achieved, no EFF; terminal ledger `835aa852`). Verified on the full published local quality gate (6924/6924 tests across 190 modules, coverage floors, `LANE differential=0`, quality gates OK).

### Added
- **Runnable judgment launch scripts (B-4)**: a Claude Code `wave_driver.py launch-verify` / `launch-outcome` writes `verify.workflow.js` / `outcome.workflow.js` beside an unchanged `dispatch-calls.json`, and `references/execution-cost-controls.md` carries the ordered `## Pre-close sequence` (`docs/audits/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality.md#OP-01`).
- **`tools/plumbrule-env` (B-4)**: runs one command in the published gate environment (no `PYTHONPATH`/`VIRTUAL_ENV`, skills runtime and Homebrew first on `PATH`) (`#OP-02`).
- **Prospective zero-falsifiability reader (B-4)**: a staged verification report's zero falsifiability sample needs a `not testable:` reason of two distinct content words (`report_preflight.falsifiability_zero_errors`) (`#OP-04`).
- **`backlog-intake` triage (B-5)**: non-blocking `low` consumer friction with a lawful workaround is recorded as `backlog-intake` with an intake reply and no autonomous delivery cycle; `toolkit-repair` steps 2–10 run only for a blocking defect, a hard-invariant violation or explicit operator direction (`references/guardian-mode.md` §8, `toolkit-repair/SKILL.md` step 1) (`docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-05`).

### Changed
- **Code-review quality (B-4)**: both code-review skills bind `references/finding-class.md` and a root-cause consolidation pass; `redo-code-review` regains the Ponytail pass, escalates recurring families and admits `New (in old code)` only on a named invariant failure; Area 4 inventories untested modules; Tier 2 severity reads `medium` (`docs/audits/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality.md#OP-03`, `#OP-04`).
- **Layout census (B-4)**: `tools/layout_census.py` flags fifteen-file and role-prefixed directories, with an offline fallback and a `medium` sprawl rule, run by both review skills (`#OP-05`).
- **Coordinator frictions (B-4)**: the generated final-block normalizer strips heading markers, and shared gap refusals speak with the caller's prefix and route (`v167 CR-05`, `CR-06`; `#OP-02`).
- **Guide readers back in the staged gate (B-5)**: the six newest-guide content readers in `tests/test_runtime_execution_contract.py` are `corpus-sweep` again, so a defective guide is refused before its commit; `tests/gate_scope.py` records that leaving the staged gate needs a run over a defective subject of the role; a `path:line` locator inside a parenthesis after a change verb is a citation, not a required edit (`docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-01`).

### Fixed
- **Hidden protected admission (B-5, `v169 CR-01`)**: `round_close.py preflight` refuses a `verification` or `outcome` draft whose `## Protected independent admission` section is hidden or missing (`draft_errors(require_admission=True)`); `round_close.py draft` and Antigravity assembly are unchanged (`#OP-02`).
- **Report-kit pre-answers (B-5, `v168 CR-01`)**: `report_kit._facts_template` emits placeholders for `Previous verification-chain head`, the second `Source` member and every card outcome instead of `none` / `implemented` (`#OP-03`).
- **Late integration-input refusal (B-5, `v168 CR-02`)**: `wave_driver.py close` and `close-round` share `launch-verify`'s integration-input validator and refuse an unpaired `--integration-path`/`--integration-repair`, or an uncommitted declared path without `--message-file`, before any step, naming the complete `close-round` route (`#OP-04`).

### Known
- The full gate ran 6,924 tests in 427.7 s (B-5 closing run); orchestration code is 4,273,193 B against the 4,324,000 B cap.
- Guardian's branches `guardian/reportkit-prevhead-20261209` and `guardian/preflight-admission-20261209` remain parked; their subjects are carried by B-5's ports.

## [16.12.79] - 2026-12-08

Package B-3 — staged-gate reclassification, close-round context auto-admission, the post-close handover sequence and SKILL.md headroom — delivered through one bounded Review Cycle to `cycle_complete` in 2 of 5 rounds (closing outcome `ed0130cb`, OP-01..OP-04 achieved, no EFF; terminal ledger `87d176c2`), plus one routing fix (`7c4314c2`). Verified on the full published local quality gate (6877/6877 tests across 189 modules, coverage floors, `LANE differential=0`, quality gates OK).

### Added
- **Post-close sequence in the final handover**: a final `close-round`'s `handover.md` keeps `## Next command` and appends `## Post-close sequence`, the ordered resolved commands `round_close.py report-kit`, the signer Workflow launch with `args.launchedAt`, `report-author --role signer`, `round_close.py report` and `wave_driver.py launch-verify`, so a coordinator no longer re-derives them from its transcript (`docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-03`).

### Changed
- **Staged gate scope**: every staged-selected reader test whose outcome cannot depend on the staged subject (synthetic fixtures and sweeps over this repository's own files) is declared `whole-tree`; the staged gate over a staged note selects 67 instead of 184 tests of the eleven reader modules, no test deleted, with `RECEIPT_ROLE_EXEMPTIONS` for the moved live readers. `dispatch_staged()` over a staged note falls from ~10.2 s to ~1.4 s and the full gate from 629.8 s to ~390 s (11,333 → 7,041 module-seconds; E2E 8,368 → 4,092) (`#OP-01`).
- **Close-round admits its own context commits**: when `close()`'s `commit` step commits `context_budget_rerecord.py apply --advance-provenance` outputs, those paths join the effective integration paths and repairs, the integration capture is refreshed and `integration_head` moves to the post-context `HEAD` before `collect`, `readiness` and `handover.md`; a final close no longer refuses at `readiness` on its first run after a `SKILL.md` or `CLAUDE.md` change (`#OP-02`).
- **SKILL.md headroom**: `impl-guide`, `impl-verify` and `start-impl` `SKILL.md` shrink to 45,812 / 45,973 / 45,565 B (from 47,952 / 47,667 / 47,614) by moving static templates and checklists into on-demand `references/impl-guide-templates.md`, `references/impl-verify-templates.md` and `references/start-impl-templates.md`; `skill_payload_budget.py` prints no headroom warning (`#OP-04`).
- **Planning always delegated**: `/review-cycle` delegates initial and replan `/impl-guide` passes, and `operator-brief` source authoring, to a fresh no-history subagent whenever the runtime supports subagents, even when the orchestrator already meets the planning rung (`references/judgment-routing.md`, `review-cycle/SKILL.md`, pinned in `JudgmentRoutingContractTests`).

### Known
- The longest gate module is now `tests.test_wave_driver_2` (~227 s).
- `skill_payload_budget`'s live-tree re-derivation test needs the largest skill at or above 45,455 B; `impl-verify/SKILL.md` sits 27 B under the 46,000 B soft line chosen here.

## [16.12.78] - 2026-12-08

Package B-2 — direct IV closure in repair verification, staged-gate scope cleanup, E2E long-pole sharding and Node 22 hint removal — delivered through one bounded Review Cycle to `cycle_complete` in 1 of 5 rounds (closing outcome `4cca1d50`, OP-01..OP-04 achieved, no EFF; terminal ledger `7be17652`). Verified on the full published local quality gate (`3a216f68`: 6869/6869 tests across 189 modules, coverage floors, `LANE differential=0`, quality gates OK).

### Added
- **Direct closure of a repaired card-bound IV**: `VerificationEvidence.resolved_target_ivs` and a repair verification's `## Resolved prior IVs` table (`| Finding | Cards | Evidence |`) close a prior card-bound `IV-nn` whose every bound card the same report freshly verifies, read alike by the phase oracle, `finding_guard.py` (`open`/`closed`) and `round_close.py resume`, so no record-only replan round is spent. A silent drop, a holistic IV, an unverified bound card, a ref not open on entry and a ref carried at once still refuse (`docs/audits/operator-findings-20261208-1146-b2-gate-speed-and-direct-iv.md#OP-01`).

### Changed
- **Staged gate scope**: 651 reader self-tests whose run reads neither `LIFECYCLE_GATE_TARGET_ROOT` nor `LIFECYCLE_GATE_STAGED_PATHS` are declared `whole-tree`; the staged gate over a staged note selects 184 instead of 835 tests of the eleven reader modules, no test deleted. `assert_staged_blob_reader_is_staged_scoped` now guards the dispatcher-bound target instead of fixture repositories; eight synthetic reader classes carry `RECEIPT_ROLE_EXEMPTIONS` entries (`#OP-02`).
- **E2E long poles sharded**: `test_admission_parity_e2e_4`, `_5`, `test_source_reports_admission_e2e`, `test_agy_delivery_e2e` and `test_refusal_route_chain_e2e` split by `TestCase` into six `_N` shards (per-family maxima `(2, 3, 1, 2, 1)`, all 20 tests kept); the longest module fell from 608 s to 302 s (`#OP-03`).

### Removed
- **Stale Node 22 hints** in `CLAUDE.md` and `handover/SKILL.md`; the host's default `node` on `PATH` is used (`#OP-04`).

### Known
- The full gate is now throughput-bound at 18 jobs (11,808 module-seconds, 656 s elapsed against 670 s at 16.12.77); a further speedup needs less E2E work, not more shards.
- `impl-guide/SKILL.md` remains 48 B under the 48,000 B target.

## [16.12.77] - 2026-12-08

Rare-mechanism debloat and gate-routing/wave-packing speedup, each delivered through its own bounded Review Cycle to `cycle_complete` (debloat: 3 of 5 rounds, closing outcome `352793bc`, OP-01..OP-05 achieved; speedup: 2 of 5 rounds, closing outcome `f24074c1`, OP-01..OP-04 achieved). Verified on the full published local quality gate (`4d4a0d79`: 6861/6861 tests across 183 modules, 5/5 coverage floors, `LANE differential=0`, quality gates 11/11).

### Removed
- **Not-read outcome recovery** (`tools/outcome_measurement_recovery.py`, `references/outcome-measurement-recovery.md`, guard and phase-contract hooks; `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-01`).
- **Append-only observation correction** (`tools/observation_correction.py`, `round_close.py correct-observation`); resume refuses a legacy correction block by name (`#OP-02`).
- **Active scoped outcome** admission, dispatch and replay across the phase contract, `round_close`, `inner_redispatch` and `round_evidence`; resume refuses a committed `Mode: scoped` outcome by name (`#OP-03`).

### Changed
- **Orchestration-code cap** lowered to 4,324,000 B (post-removal bytes x 1.02, operator decision G-451; `#OP-05`).
- **Staged reader batching** in `tools/lifecycle_gate_dispatch.py`: consecutive staged-artifact `unittest` reader gates run in one internal batch child in fail-stop order (8 gates, 1 reader process instead of 7; `docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md#OP-01`).
- **Fast-tier Codex effort**: `launch_preconditions.fast_tier_effort` resolves Luna `economy` and the coordination/research cardless classes to `high`; `standard` stays `max`, the protected pair stays `gpt-6.2-sol`/`ultra`, explicit `gpt-6.2-astra` is still admitted (`#OP-03`).
- **Wave packing**: `guide_card_plan_assignments` admits a stated upward mixed-tier single-agent bundle and still rejects demotions; `impl-guide/SKILL.md` Step 4 tightened to 47,952 B (`#OP-04`).

### Fixed
- **Context-free replan checks after an effect replan**: `round_close.chain_closing_evidence` supplies committed closing outcomes and the retained `outcome-entering-ref-accounting-v1` file whose rows cover every emitted ref to `prospective_replan_errors`, the target-IV first dispatch and `_oracle_dispatch_reading`; absent, tampered or ambiguous accounting still refuses by name (`#OP-02`).

### Known
- Resuming an in-flight cycle that holds committed `Mode: scoped` outcome reports (Cheatboard v5) now refuses by name and needs its own repair route.
- `impl-guide/SKILL.md` is 48 B under the 48,000 B target; the target cannot be re-derived under the 50,000 B hard cap, so the next growth must trim.

## [16.12.76] - 2026-12-07

Signer speedup, embedded mechanical-report template, and macOS `/var` canonical-path fix verified on the full published local quality gate (`4e3a94ad`: 6954/6954 tests across 193 modules, 5/5 coverage floors, `LANE differential=0`).

### Changed
- **Signer `facts-signed.json` skeleton in `tools/report_kit.py`** (`c87f51d3`, `4e3a94ad`):
  - Embed a live, renderable `mechanical-report-v1` JSON skeleton (pre-populated with `Source guide`, `Attempted card subset`, `Total cards`, `Card results`, and all non-reserved sections, plus explicit bare-integer exit-code format rules) directly inside `signer-brief.md` so Signers stop reading toolkit source files to reverse-engineer the schema.
- **Single-author Codex Signer effort on `gpt-6-luna`** (`c87f51d3`, `tools/implementation_authorship.py`):
  - Resolve single-author Codex Signers on fast-tier `gpt-6-luna` releases to `high` instead of `max` (matching Claude's `sonnet/high` single-author signer) while keeping writers on `max` and accepting committed historical reports signed at `max`.

### Fixed
- **macOS `/var` and `/tmp` root alias in `tools/protected_gate_evidence.py`** (`c87f51d3`):
  - Normalize macOS system root aliases (`/var` → `/private/var`, `/tmp` → `/private/tmp`) in `_canonical_path` when no user symlink is present, preventing false `SAME_HEAD_GATE_REFUSED: evidence path must be canonical` errors on `$TMPDIR` paths while continuing to refuse symlinked files and subdirectories.

### Known
- Direct IV closure inside repair verification, remaining non-blocking friction from Cheatboard R4/R5, the de-bloating phase (`not-read-recovery`, `measurement_repair`/`supplement`, `observation_correction`, and retiring scoped-outcome replay after active cycles close), and `docs/audits/pragmatic-review-report-v167.md` (`CR-05..CR-12`) remain queued for subsequent releases.

## [16.12.75] - 2026-12-07

Skill and scheduling contract update making `--scoped` `/outcome-review` explicit opt-in only, verified on the full published local quality gate (`caabedf4`: 6951/6951 tests across 193 modules, 5/5 coverage floors, `LANE differential=0`).

### Changed
- **Scoped `/outcome-review` is now explicit opt-in only** (`796d8f99`, `caabedf4`):
  - Updated `review-cycle/SKILL.md`, `outcome-review/SKILL.md`, `references/goal-loop.md`, and `references/review-cycle-scheduling.md` so delivery loops (including continuous/unattended mode) never auto-launch `--scoped` `/outcome-review` during dirty or parked-card rounds.
  - Default delivery waits for cumulative clean and runs closing `/outcome-review` once. Historical scoped-outcome replay code in `tools/round_close.py` and `references/review-cycle-phase-contract.py` stays intact so active cycles carrying committed scoped reports finish cleanly.

### Known
- The remaining eight medium/low items from `docs/audits/pragmatic-review-report-v167.md` (`CR-05..CR-12`) and the planned de-bloating phase (`not-read-recovery`, `measurement_repair`/`supplement`, `observation_correction`, and retiring scoped-outcome replay after active cycles close) remain queued for subsequent releases.

## [16.12.74] - 2026-12-07

Whole-class fix for context-free internal oracle reads after a committed scoped outcome, verified on the full published local quality gate (`79525361`: 6951/6951 tests across 193 modules, 5/5 coverage floors, `LANE differential=0`).

### Fixed
- **Context-free internal oracle replay of committed scoped outcomes** (`79525361`):
  - Internal callers of `round_close.resume_machine()` that do not accept `--outcome` / `--outcome-accounting` (`round_close.prospective_replan_errors`, `inner_redispatch.admit`, `round_evidence._oracle_dispatch_reading`, and `observation_correction`) previously deadlocked target-IV replan staging and first-dispatch preflight whenever an earlier round had published a valid scoped outcome (`committed scoped report omitted from explicit replay`).
  - Added internal `_replay_committed_scoped: bool = False` on `resume_machine()` / `_ClosingOutcomeReplay` and enabled it across all four context-free internal callers: committed scoped reports for `current_head` are queued in Git ancestry order and validated through the exact same `_replay_scoped_outcome()` checks with deterministic EFF accounting derived from their own `## Findings` rows and the replayed round cost. Public `resume` and `observe` keep `_replay_committed_scoped=False` and continue to refuse omitted explicit outcomes.

### Known
- The remaining eight medium/low items from `docs/audits/pragmatic-review-report-v167.md` (`CR-05..CR-12`) remain queued for `16.12.75`.

## [16.12.73] - 2026-12-07

Hotfix for multi-round scoped-outcome replay verified on the full published local quality gate (`ba2eacd0`: 6950/6950 tests across 193 modules, 5/5 coverage floors, `LANE differential=0`).

### Fixed
- **Scoped outcome history order in `tools/round_close.py`** (`ba2eacd0`):
  - `_replay_scoped_outcome()` previously passed `(added, observation_commit)` to `_require_history_order()` — reversing the prior-observation check used by its two siblings (`_replay_not_read_recovery()` and `_replay_outcome_group()`) and unconditionally refusing every scoped outcome emitting any `EFF` in round >= 2 or after `O(n)` with `scoped outcome observation contradicts committed history order`.
  - Enforces `observation_commit < added` (strict, skipping `None`/`AFTER_HEAD`), matching the other two outcome replayers and keeping the negative control for out-of-order prior observations.

### Known
- The remaining eight medium/low items from `docs/audits/pragmatic-review-report-v167.md` (`CR-05..CR-12`) remain queued for `16.12.74`.

## [16.12.72] - 2026-12-06

Two whole-class consumer fixes verified on the full published local quality gate (`e6d0d8a1`: 6949/6949 tests across 193 modules, 5/5 coverage floors, `LANE differential=0`).

### Fixed
- **Global-gate recovery lifetime class** (`ad39aa6a`, `references/review-cycle-phase-contract.py`):
  - Keep `_global_gate_recovery_cards` alive across `accept_implementation()` and clear it only inside `_accept_verification()` after real verdicts land in `cumulative_outcomes` (fixes `training`'s refusal `an open target IV requires its replanned guide before another verification` when resuming after `GLOBAL_GATE` with an open target IV).
  - Unify dirty-card ownership inside `_dirty_target_cards()` so `_target_iv_replan_due()`, `accept_target_iv_guide()`, and `begin_implementation_attempt()` all share one owner — blocking premature target-IV replans over unverified recovery cards.
  - Exclude discharged `_card_closures` from `_global_gate_recovery_cards` in `resume_global_gate()` and `required_implementation_cards()`, and retain recovery state if a second `GLOBAL_GATE` stop occurs.
- **Native Codex capabilities validation & newest-line Luna fast tier** (`e6d0d8a1`, `tools/codex_native.py`, `tools/workflow_codex.py`):
  - Parse host-exposed `collaboration.spawn_agent` per-model reasoning efforts from `parent_record` and validate `native.json` before `prepare` reserves. Refuses unsupported efforts (such as `ultra` on `gpt-6-luna`, whose strongest exposed effort is `max`), models absent from the host schema, and silently omitted newer releases of any declared model line.
  - Replace hardcoded `FAST_TIER_MODELS = {"gpt-6-luna"}` with `codex_line_version` matching for any GPT-6+ `luna` line release.

### Known
- The remaining eight medium/low items from `docs/audits/pragmatic-review-report-v167.md` (`CR-05..CR-12`) remain queued for `16.12.73`.

## [16.12.71] - 2026-12-06

Direct overhead-cuts and consumer-unblock release on `claude/delivery-overhead-cuts-20261013` (`d5bacff9`, full published local quality gate green: 6946/6946 tests across 193 modules, 5/5 coverage floors, `LANE differential=0`). Delivers all six 16.12.71 speed defaults (`docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md#OP-01..OP-06`), all four Cheatboard consumer unblockers (`docs/audits/pragmatic-review-report-v167.md#CR-01..CR-04`), three anti-bloat guardrails, and in-memory lifecycle-guard speedups.

### Added
- **Anti-bloat guardrails**:
  - `tools/skill_payload_budget.py` enforces an orchestration code ceiling (`4,420,000 B`) across `tools/` and `references/`, and `tools/lifecycle_gate_dispatch.py` gains `--consumer-core` for fast consumer-critical triage.
  - `tools/refusal_route.py` defines five closed hard-refusal invariants alongside advisory warnings so new toolkit repairs do not keep inventing bespoke fatal stops.
  - `toolkit-repair/SKILL.md` records an explicit anti-bloat intake threshold and subtractive repair triage.
- **Speed defaults (OP-01..OP-06)**:
  - **Luna fast tier by default** (`OP-01`): delegated Luna writers default to the fast service tier with an explicit standard-tier opt-out while keeping legacy/unannotated specs readable.
  - **Worktree writer scratch** (`OP-02`): writers provision an ignored scratch directory inside their own worktree and bind `writer_checks` `TMPDIR` there.
  - **Proactive remaining-wave `plan_admission` dry-run** (`OP-03`): every `close_round` / `close_integration` dry-runs `plan_admission` across remaining waves and surfaces warnings in handover before `prepare` reserves.
  - **Two-pass `apply --advance-provenance` in final `close`** (`OP-04`): final close completes both provenance passes and resumes safely when context outputs are already staged.
  - **Cumulative admissibility before `full-gate`** (`OP-05`): `close_round --final` runs cumulative `collect`, `readiness`, and admission checks before spending the full gate.
  - **One automatic in-round repair redispatch for `FAILED` cards** (`OP-06`): both native writers and delegated receipts with unfixed `FAILED` cards receive one `prepare --cards` handover per card per attempt.
- **Worker prompt hygiene**: briefs forbid signer re-measurement and guard workers against interactive zsh glob/expansion stalls.

### Fixed
- **Cheatboard consumer unblockers (v167 CR-01..CR-04)**:
  - **Structural implementation-report classification** (`CR-01`): removed all 17 `-impl-report-` filename-token checks across `references/review-cycle-phase-contract.py` and `tools/round_close.py`; replay classifies implementation reports by structure via `finding_guard._classify_lifecycle`.
  - **Effective `Stall window` comparison** (`CR-02`): `resume` and package preflight compare effective Stall window values (absent = 2) rather than raw lines.
  - **Native rollout turn counting** (`CR-03`): native rollout readers count turns by `task_started` events rather than `turn_context` rows, so an opening `auto-compact-0` context no longer reads as a resumed writer.
  - **Protected Darwin sandbox route** (`CR-04`): `references/full-measurements.md` routes toolchains blocked by Darwin per-user write boundaries (e.g. SwiftPM/Xcode) to bound same-HEAD host gate evidence instead of recording a false `FAIL`.
- **In-memory performance cuts** (zero disk persistence):
  - `tools/claude_models.py` fast-paths fresh model caches; `tools/round_close.py` parses `finding_guard` once per `progress`/`observe` call.
  - `references/finding_guard.py` batches landed-commit resolution via `git cat-file --batch-check` and uses a CommonMark-safe fast path in `_naming_mentions`.

### Known
- The remaining eight medium/low items from `docs/audits/pragmatic-review-report-v167.md` (`CR-05..CR-12`) remain queued for `16.12.72`.

## [16.12.70] - 2026-12-05

The v166 package, delivered through `/toolkit-repair` (G-450: `docs/audits/pragmatic-review-report-v166.md` CR-01..CR-11; guide `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md`, 22 cards in three waves). One same-guide repair (IMPL-12, IMPL-13, with a measurement repair supplement for IMPL-12's host reader) and one record-only target-IV replan (`…-impl-guide-20261205-1044.md`) followed. The cycle is complete: all cards verified, no target IV open, and the closing outcome measured CR-01..CR-11 achieved (`docs/audits/outcome-review-pragmatic-review-report-v166-20261205-1301.md`). Three of 20 delivery rounds were spent.

### Added
- **Class history** (CR-01, IMPL-3..5): `tests/class_history.py` puts each seed's pre-fix bytes back over a copy of the tree and requires its class census to report it, so a census is proven on its own class's past and not only on siblings it already reads. A fix that closes a class finding appends its seed to `CLASS_HISTORY_SEEDS`, and the verifier runs it.
- **Intake on a second sighting** (CR-10, IMPL-6): a defect seen twice makes `toolkit-repair` step 1's intake due before the next wave.
- **Unmarked Definition-of-Done bullets are refused** (CR-08, IMPL-11, IMPL-20): every bullet carries a `reading:` or a `judgment:` mark. The staged guide gate refuses an unmarked one, and each close runs every bullet's reading.
- `CHAIN_MATRIX` cells in both layouts for the global-gate floor's plain resume, unmarked DoD bullets, `with-run` recovery, wave-close reach and same-wave redispatch (IMPL-17..19, IMPL-21, IMPL-22).

### Fixed
- **A BLOCKED handover's refusal names its route** (CR-02, IMPL-1): a refusal that renders the oracle's BLOCKED handover ends with the exact `resume … --global-gate-resumption` command instead of `Next: none`.
- **One reach owner** (CR-03, IMPL-7, IMPL-14, IMPL-15): `gate_depth.test_reach` selects the tests a change reaches. A writer whose change alters a refusal text runs every module that spells it, in both layouts. Each non-final wave close runs the diff's reach set in both layouts, plus ruff and mypy over the diff and that wave's card readings.
- **One gap deriver** (CR-04, IMPL-13): `round_evidence.round_gaps` walks a round's collections once for `launch-verify`, `launch-outcome` and `terminal`.
- **Attempt identity** (CR-05, IMPL-8, IMPL-16): the attempt owner's record reads and the wave driver's attempt forms route through `attempt_identity`.
- **Both layouts are checked, not claimed** (CR-06, IMPL-10): the lane's "builds both layouts" reasons are predicates a census checks, and the unpaired delivery-flow cells gain a layout-new sibling.
- **Delegated corpus admission** (CR-07, IMPL-9) reads the `writer_checks` ledger record, not the integrator's prose table.
- **Flaky fixture repack** (CR-09, IMPL-2): fixture repositories start no automatic Git maintenance.
- **Returned artifact path** (CR-11, IMPL-12): the protected owner returns the artifact path it preflighted, so the orchestrator no longer names it by hand.
- Nine cross-module regressions from wave 1, caught by the D10-B checkpoint gate before verification, were repaired out of wave (`c09bfe19`).

### Known
- The defects met while delivering this release are queued for 16.12.71 through `/toolkit-repair`. They include an all-record-only round's close refusing with a dead-end `--skip integrate` route (the lawful form is `--writer <base>`), and `repair-preflight`'s route omitting `--supplement`.

## [16.12.69] - 2026-12-04

The v165 package, delivered through `/toolkit-repair` (G-447: `docs/audits/pragmatic-review-report-v165.md` CR-01..CR-06 with `docs/audits/pragmatic-review-report-v164.md` CR-01..CR-07 as the second root; guide `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110.md`, 16 cards in four waves plus one in-round redispatch). All 16 cards verified (`…-verify-report-20261204-1925.md`); the low IV-01 (a test strength of IMPL-9) and the closing outcomes continue in the same cycle after this release (operator D28-A).

### Fixed
- **The szallas global-gate block** (CR-01, IMPL-1..3): a global-gate resumption whose blocked verification has no kept verdicts classifies that verification's IV rows by the package floor, so a below-floor IV no longer stops `resume` at the scope gate. Replayed on a copy of the consumer at `9d9ff299`: 16.12.68 read `SCOPE GATE`; 16.12.69 reads `verify dirty`, next attempt 2, the IV under `open_below_floor_ivs`, and `repair-preflight` admits the repair; no protected owner started (shims exit 97).
- **Target-subset refusals name their route** (CR-02, IMPL-2): `observe` names the exact `--target-subset` list the replay admits, and `correct-observation --restore <IV ref>` restores a committed target IV a subset omitted.
- **Within-collection gaps** (CR-03, IMPL-4): both gap derivers read every writer base of a collection, so a range inside a `--with-run` collection is captured; `launch-verify` no longer needs a patched toolkit.
- **Attempt context** (CR-04, IMPL-5): only the steps that take it receive it; an effect-branch attempt's own committed report is admitted at `launch-verify`.
- **Delegated lightweight rows** (CR-05, IMPL-6): the delegated close reads a corpus row behind an environment-only prefix and refuses `LIFECYCLE_GATE_*` names in it.
- **report-kit's signer brief** (CR-06, IMPL-7) lists every card of the basis it binds, `--with-run` siblings included.
- **Writer test scope** (v164 CR-05, IMPL-8) names the tests that pin a changed refusal text and each owned module in both layouts; **the close admits declared integration paths and `_2` shards** (v164 CR-06, IMPL-9).
- Three in-cycle regressions caught before verification and repaired out of wave (`cc60cce5`): the inner-gap check honours receipt-covered ranges, a derived `_2` shard is owned but never required, and a mypy type error in `resume`.

### Added
- `CHAIN_MATRIX` cells for the global-gate floor, the `with-run` round and the effect-branch attempt, each to `cycle_complete` and `terminal` in both layouts (IMPL-3, IMPL-10, IMPL-11); v164 CR-01..CR-04 and CR-07 re-measured at target (IMPL-12..16).

### Decisions
- G-447 and G-448 are coordinator defaults recorded for Mateusz's review (`docs/audits/operator-decisions-20261204-1057-v165-admission-and-szallas-handback.md`); the szallas hand-back is a plain resume from `9d9ff299`.

## [16.12.68] - 2026-12-04

The `toolkit-repair` package (`docs/audits/operator-findings-20261203-1439-toolkit-repair.md` OP-01..OP-07, decisions G-444 D1–D9 = A, P14, P17; guide `…-impl-guide-20261203-1447.md`, two rounds, the target-IV replan `…-impl-guide-20261204-0205.md`, then the EFF-01 effect guide `…-0406-impl-guide-20261204-0415.md`, two rounds). Every card was verified, the closing outcomes measured OP-01..OP-06 and then EFF-01 (OP-07's v164 sites) achieved, and the cycle reached `cycle_complete` in 5 of 20 rounds.

### Added
- **`/toolkit-repair`** (OP-02, OP-06, G-444): one owner for a toolkit defect, from report to release in ten steps — consumer copy under `.plumbrule/tmp.noindex`, a scoped class-form `/pragmatic-review`, admission, delivery through G-162, a two-layout chain cell to `terminal`, replay, release, and the consumer's resume commands. `references/continuous-mode.md`, `references/guardian-mode.md` §8 and `start-impl` point to it; continuous mode no longer skips a blocked step.
- **One attempt-identity owner** (OP-01): `tools/attempt_identity.py` derives the delivery round, budget cycle and dispatch; every other site calls it or is classified (`tests/test_attempt_identity_census.py`), and abdiag's attempt shape reaches `terminal` in both layouts.
- **Every chain refusal names its route** (OP-03, P17): the seven lifecycle files' refusals end with one `Next:` (`tools/refusal_route.py`), a refusal of committed bytes is mirrored or correctable, and `tests/test_refusal_route_census.py` fails a new unswept raise; abdiag's refused cycle followed through its route reaches `terminal` in both layouts.
- A `Prior fix:` clause for class findings (OP-04) and the repair-cycle counting rule stated where a consumer reads it (OP-05).

### Fixed
- OP-07 / v164 CR-01..CR-04 (EFF-01): model refusals print `python3 <resolved-toolkit>/tools/claude_models.py …` recipes, with a census of target-relative recipes; `contract_identity` refuses a contract the identity reader would not admit; the final close refreshes the Claude model catalogue only for the registered Claude runtime family (agy and Codex rounds start no `claude`); `_reader_visible` keeps comment and strike text inside code spans and treats a backslash-escaped backtick as literal.

### Decisions
- G-445 and G-446 are coordinator defaults recorded for Mateusz's review: IMPL-4 repaired `references/finding_guard.py` now, and BC-8's two byte-pinned clauses are ruled against its criterion (`docs/audits/operator-decisions-20261204-0546-toolkit-repair-eff-bc8.md`).
- v164 CR-05..CR-07 stay queued under the cycle's `D-01`.

## [16.12.67] - 2026-12-03

Full plumbrule delivery under Antigravity (`docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` OP-01..OP-04; guide `…-impl-guide-20261202-2202.md`, four rounds, then the target-IV replan `…-impl-guide-20261203-0937.md`, round 5). Every card was verified, the four carried IVs closed, the closing outcome measured OP-01..OP-04 achieved, and the cycle reached `cycle_complete`. The verifier's live acceptance (G-441) ran a sample `/review-cycle` under agy to `cycle_complete` twice, with every protected role admitted at its plan's Google model.

### Added
- **Protected delivery under agy** (OP-01..OP-04). Every protected role gets an `agy-swarm-launch-plan-v1`: writers, the report signer, the verifier, the outcome owner and the terminal owner. A `share` writer's work is carried into its provisioned worktree before `kill`. The `antigravity` native record adapter proves authorship, model/effort, an unaltered return and a single terminal writer from the retained `agy-swarm-collection-v1`. Judgment roles are floored at `gemini-4-neon-xhigh` (G-440). The `ANTIGRAVITY_PROTECTED_STEP` refusals are gone.
- **The agy verifier and outcome owner draft first, and the host binds admission** (IV-01, G-442). Under agy, `launch-verify` and `launch-outcome` tell the member to read, judge and draft. The host then reruns the launch with `--collect`, which admits the retained collection and binds the record into the report before publication. The Claude and Codex payloads are unchanged.
- An end-to-end cell drives the agy delivery route to `cycle_complete` in both layouts. It replays agy-shaped records, including members that recovered from tool errors, and its negative controls reproduce each live refusal.

### Fixed
- agy member names follow agy's lowercase grammar. The agy writer brief no longer pins the provisioned worktree.
- The agy member proof admits a recorded tool error (step status 7 with `error_details`) and still refuses an unfinished step (IV-03, IV-04).
- `launch-outcome` under agy provisions `--target` as a clean checkout of `--head`.
- The staged verification readers accept the canonical `pre-admission-blocked-v1` report (IV-02).

### Decisions
- G-442 and G-443 are coordinator defaults recorded for Mateusz's review. G-442 is the host-bound judgment admission. G-443: an agy 429 quota stop is an external stop, and the live acceptance resumes from committed state.

## [16.12.66] - 2026-12-02

The one-card OP-05 package (`docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261202-2035.md`, Mateusz's G-438-Q1): verified on its first attempt, outcome achieved, `cycle_complete`.

### Fixed
- **The PR/Jira change summary refuses exactly the placeholders its skeleton wrote** (OP-05). `summary_skeleton` records every token it writes in `placeholders`, and `summary_refusals` refuses a recorded token left in any cell, case-folded. The angle-bracket guess is gone, so real shell, XML and SQL values with `<`/`>` pass. A summary without a record is checked against a fixed list (G-439).

### Added
- Source report for full plumbrule delivery under Antigravity (`docs/audits/operator-findings-20261202-2109-antigravity-delivery.md`), with its route decisions G-440 and G-441; its delivery cycle follows.

## [16.12.65] - 2026-12-02

Delivery of G-423 (`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`, guide `…-impl-guide-20261201-2136.md`), merged with `main` 16.12.58–16.12.64.

Evidence:
- Verifications `…-verify-report-20261202-1533.md` (IMPL-1–4, IMPL-6, IMPL-7 verified), `…-1853.md` and `…-1957.md` (IMPL-5 partial). The cycle stopped on a stall after three attempts (G-438). OP-05 continues in its own one-card cycle (G-438-Q1).
- [`pragmatic-review-report-v160.md`](docs/audits/pragmatic-review-report-v160.md) (CR-01 landed, G-432).

### Added
- **Critical business paths.** A repository record of its critical paths and a per-card critical-path line in guides. Verification reports unit-level-only evidence as its own state, and outcome review separates running-app from stub evidence. Planner packets, writer briefs and protected verifier/outcome payloads include the critical-path context through code (IMPL-1..4, IMPL-7).
- **PR/Jira change summary.** `pr-export` renders a "what this touches and what to check by hand" summary from the cards and the diff, and refuses it until complete (IMPL-5; its placeholder rule is still being refined under OP-05).
- **Running-app lane as a CI job.** The lane is a CI job, and the guide rules enforce it (IMPL-6).

### Fixed
- **The delegated collector reads each card's status only at its status position** (v160 CR-01): a later readings line led by a card ID no longer refuses the whole executor report.

## [16.12.64] - 2026-12-02

Antigravity (`agy`) support, shipped from `main` (16.12.63) on the operator's request.

Evidence:
- [`operator-findings-20261202-1549-antigravity-runtime.md`](docs/audits/operator-findings-20261202-1549-antigravity-runtime.md) (OP-01, OP-02 landed, G-436).

### Added
- **The skills run under Antigravity at the operator's Google model mapping.** `tools/agy_models.py` owns the mapping, which uses Google models only:
  - Opus → Neon.
  - Sonnet → Neon, one effort level lower.
  - Fable → Carbon.
  - Haiku → Hydrogen.

  An effort the agy line lacks takes the strongest level below it, and IDs resolve against the live `agy models` listing. `references/antigravity-runtime.md` covers detection, the `swarm` launch call and the boundary.
- **`install.sh` links every skill into `~/.gemini/config/skills/`** when `agy` is present. `uninstall.sh` removes the links, and `SKIP_ANTIGRAVITY=1` skips the target.

### Not yet supported
- **Protected delivery steps under `agy`.** Writer waves, report signing, `launch-verify`, the protected verifier and the outcome and terminal owners refuse `antigravity` before any dispatch, with `ANTIGRAVITY_PROTECTED_STEP` naming the Claude Code or Codex route. Full support through an agy launch and record adapter is the next cycle.

## [16.12.63] - 2026-12-02

Hotfix from `main` (16.12.62) for a consumer repair attempt whose implementation report could not be built.

Evidence:
- [`pragmatic-review-report-v163.md`](docs/audits/pragmatic-review-report-v163.md) (CR-01 landed, G-434), reported by the consumer session abdiag.

### Fixed
- **An attempt context is identified by its content, not its path** (v163 CR-01, 3 instances). Two waves of one repair attempt prepared with byte-identical `repair-preflight` outputs saved at two paths were refused by `report-kit` ("run directories name different attempt contexts") and silently split by the final close, which read only the later wave. `round_evidence.attempt_context_digest` (SHA-256 of the canonical JSON, equal to the file's `shasum` for `repair-preflight` output) is now the one predicate in `report-kit` and in the final close's earlier-wave resolution. Contexts with different content still refuse, naming each path, its digest and the fix. Both layouts run the consumer's shape end to end.

## [16.12.62] - 2026-12-02

Hotfix from `main` (16.12.61) for a consumer repair round stopped at its spent cap.

Evidence:
- [`pragmatic-review-report-v162.md`](docs/audits/pragmatic-review-report-v162.md) (CR-01 landed, G-433), reported by the consumer session abdiag.

### Fixed
- **A repair-round object is decided by one predicate at every point that reads it, and the earliest refusal names the lawful fix** (v162 CR-01, 8 instances). A blocked writer's close names its two routes; a roots refusal names both lists; a `landed` row no longer conflicts once its planning card verifies; a below-floor Probe-defect IV admitted by `measurement-repair` is admitted by `begin_implementation_attempt`; a parallel verification is refused by resume and draft preflight as observe refuses it; a free planned dispatch after a spent repair of the same batch is refused naming the next identity.
- **An operator grant continues a spent repair attempt, not only an initial one** (instance 8). `inner_redispatch.py --amend-request` takes a grant keyed by the exact (guide, feedback) pair with `report: none`; every safeguard stays (one quoted, digested operator-typed message; finite `additional`; effective bound at most 9; consecutive cycles; commit before dispatch; refusal of an unspent cap or a reused authorization). Both layouts run the consumer's shapes end to end.

## [16.12.61] - 2026-12-02

Hotfix from `main` (16.12.60) for a consumer repair round that could not finish.

Evidence:
- [`pragmatic-review-report-v161.md`](docs/audits/pragmatic-review-report-v161.md) (CR-01 landed, G-430), reported by the consumer session abdiag-readout-fixes.

### Fixed
- **A measurement repair whose reader lives inside a committed lifecycle artifact no longer projects that artifact into a writer's scope** (v161 CR-01). When a Probe-defect IV's reader was a `Read how` cell inside the guide, `prepare` admitted the guide to the writer and told it the reader could be edited; `collect` then refused the rewritten guide, and restoring it was refused by the writer-union check, so the round could not finish. The projection now admits no in-artifact reader; the brief says the reader admits no edit and the verifier applies the IV's adopted Recommendation from the supplement; `repair-preflight` and `measurement-repair` report `immutable_readers` before any writer runs. A reader file outside the lifecycle roots stays editable. Both layouts run the consumer's shape end to end.

## [16.12.60] - 2026-12-01

Evidence:
- [`pragmatic-review-report-v158.md`](docs/audits/pragmatic-review-report-v158.md) CR-01 and verification `…-0837-verify-report-20261201-1815.md` IV-01, both landed (G-427, Mateusz's D2-A).

### Fixed
- **Seven readers compare folded lifecycle identities instead of a folded and a physical spelling** (v158 CR-01, `First found by: differential`). In a `docs/plumbrule/` repository, `round_close` replay and `package-preflight` with spent rounds, a continuation after an operator grant, `correct-supplement`, a scoped outcome's declared-scope table and emitted EFF refs, the unadmitted-writer deviation line and `amend` refused work every other reader accepted, and `context_packet` bound one source twice (once under a path naming no file). The layout-differential lane's 26 held tests are SAME: `KNOWN_DIFFERENTIAL` is empty and the lane reads `differential=0 held=0`.
- **A `correct-source` restatement of a verification written before 16.12.59 passes its staged reader** (G-424-Q4). The class reader reads a proven restatement as its committed original, so IV rows without `First found by:` are not refused; a successor that changes or adds an IV row is still read as new.
- `CLAUDE.md` names `report_preflight.finding_classes` in the staged gates as the `First found by:` enforcer; `tools/first_found_by.py` only counts (verification 1815 IV-01).

## [16.12.59] - 2026-12-01

Evidence:
- the layout-differential lane cycle (Mateusz's G-408 item 2): source [`operator-findings-20261201-0831-layout-differential-lane.md`](docs/audits/operator-findings-20261201-0831-layout-differential-lane.md), closing outcome [`outcome-review-operator-findings-20261201-0831-layout-differential-lane-20261201-1834.md`](docs/audits/outcome-review-operator-findings-20261201-0831-layout-differential-lane-20261201-1834.md) with OP-01..OP-03 achieved, 1 round;
- [`pragmatic-review-report-v158.md`](docs/audits/pragmatic-review-report-v158.md) (CR-01, the lane's first product differentials, filed and held; fix queued for 16.12.60);
- decisions G-422, G-423, G-425 and G-426 (`docs/audits/operator-decisions-*-ldr-cycle-and-consumer-queue.md`).
- Includes 16.12.58 (hotfix from `main`).

### Added
- **A layout-differential lane inside the full gate** (G-408 item 2). `tests/artifact_layout.py` is one test layout seam: `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` rewrites the lifecycle path literals of `tests.*` modules to the `docs/plumbrule/` layout, `identity()` marks a folded identity, and a census places every lifecycle test module in `LANE` or `NOT_IN_LANE` with a reason. `python3 tools/concurrent_test_run.py` at depth `full` runs the 11 lane modules a second time in layout `new` (no coverage shard); a test whose outcome differs is re-run alone in each layout and printed `DIFFERENTIAL` (the run fails), `HELD` under a filed ref in `KNOWN_DIFFERENTIAL`, `STALE` or `FLAKE`. `--layout-differential` runs the lane alone (about 264 s). The first run held 26 product differentials under v158 CR-01.
- **Every new `CR-`, `LCR-` and `IV-` row records who first found it.** `references/finding-class.md` adds the `First found by:` clause (`consumer`, `matrix`, `review` or `differential`, optional ` — {evidence}`); `finding_classes` refuses a missing, doubled or unknown-word clause in new source and verification reports. `tools/first_found_by.py` holds a seed of the 35 class rows of pragmatic reviews v130–v157 (consumer 21, review 11, matrix 3) and prints the counts per release.

## [16.12.58] - 2026-12-01

Hotfix from `main` (16.12.57) for a consumer cycle stopped at its round-4 verification.

Evidence:
- [`pragmatic-review-report-v159.md`](docs/audits/pragmatic-review-report-v159.md) (CR-01, CR-02 landed, G-424), reported by the consumer session travelio-creative (cycle 5).

### Fixed
- **Every admission point judges `Source reports` by resume's one accepted set** (v159 CR-01). `round_close.source_report_tuples` holds the set resume already accepts: the Goal roots, or an EFF or target-IV replan guide's own Source. Draft preflight, implementation readiness, the staged-gate reader and resume all judge by it, and the verifier payload names its authoritative member. A wrong value now stops before commit, instead of after it at `observe`/`resume` ("report Source reports differ from Goal roots").
- **`round_close.py correct-source` corrects a committed verification whose only defect is its `Source reports` line** (v159 CR-02). It writes a later-stamped restatement of the original's bytes with only that line corrected. Resume reads the corrected value and keeps the original as the attempt's link: same round, cost, verdicts and IV identities. The guard proves the restatement byte for byte, and no chain reader counts it as a tip. Any other changed byte is refused. Both layouts run the consumer's shape end to end.

## [16.12.57] - 2026-12-01

Evidence:
- the lifecycle path types cycle (Mateusz's G-408 item 1): source [`operator-findings-20261130-2340-lifecycle-path-types.md`](docs/audits/operator-findings-20261130-2340-lifecycle-path-types.md), closing outcome [`outcome-review-operator-findings-20261130-2340-lifecycle-path-types-20261201-0730.md`](docs/audits/outcome-review-operator-findings-20261130-2340-lifecycle-path-types-20261201-0730.md) with OP-01..OP-03 achieved, 2 rounds;
- [`pragmatic-review-report-v157.md`](docs/audits/pragmatic-review-report-v157.md) (CR-01 landed, G-420);
- a consumer-reported documentation gap (travelio-creative).

### Changed
- **A folded lifecycle identity and a physical repository path are distinct types** (G-408 item 1). `tools/lifecycle_paths.py` is the one owner:
  - it defines `LifecycleRef` and `PhysicalPath` (`NewType`);
  - it holds the only conversions, `canonical_ref`, `physical_path` and `committed_physical_path`;
  - it holds the typed Git and disk sinks `blob_at`, `history` and `read_artifact`.

  Strict mypy now refuses a folded ref or a bare `str` at a sink, and a physical path compared with an identity. Ten releases since 16.8.1 repaired one instance of this class at a time. Every lifecycle Git and disk read in `tools/` routes through the sinks. `tests/test_lifecycle_path_census.py` fails on a new one that is neither typed nor classified with a reason. There is no runtime behaviour change. Named residuals: a bare-`str` comparison, batch `cat-file` reads and indirect `root / x` reads.

### Fixed
- **One gap rule serves `launch-verify` and `launch-outcome`** (v157 CR-01). An orchestrator integration commit between waves that the final close adopted through `--integration-path`/`--integration-repair` was admitted at verification and refused at the closing outcome ("lifecycle gap contains non-lifecycle paths"). Both now call `_gap_commits_admitted`, which accepts such a commit when a supplied collection's `integration_repair` declares each of its non-lifecycle paths with a reason naming the commit. An unadopted gap commit is now refused at `launch-verify`, before the verifier runs. Both layouts run the chain to terminal (`tests/test_integration_gap_e2e.py`).
- **A target-IV replan's first `prepare` is documented completely.** Besides the replan-source `feedback`, it needs `--verification <that report>` and an explicit `--cards`, and an EFF first pass also needs `--attempt-context` (`references/execution-cost-controls.md`).

## [16.12.56] - 2026-11-30

Evidence: [`pragmatic-review-report-v154.md`](docs/audits/pragmatic-review-report-v154.md) (CR-01 landed, G-416, the operator-requested admission-parity sweep G-413), [`pragmatic-review-report-v156.md`](docs/audits/pragmatic-review-report-v156.md) (CR-01, CR-02 landed, G-417), consumer-reported by szallas; and a consumer-reported documentation mismatch from travelio-creative.

### Fixed
- **A Claude protected verifier or outcome owner fits a round of any size** (v156 CR-01). `launch-verify` and `launch-outcome` hard-coded `protected-dispatch-request-v1`, which makes the owner read every bound original in full. The publication text also made the owner return its whole report inline, admission included. A consumer round with 18 cards and 40 writers carried 1,295,980 B of originals and a 255,974 B admission, so its verifier stopped before reading a card. A Claude owner now gets the v2 on-demand request, which the contracts already sanctioned. It receives the launch's own `read_source_command`, writes its report to `report_draft`, preflights it, and returns only the path, byte count and SHA-256. The admission stays embedded in the report and is validated as before. The Codex transport keeps v1. Regressions: `tests/test_protected_on_demand_e2e*.py`.
- **On-demand card and section selectors resolve in layout `new`** (v156 CR-02). `read-source --selector IMPL-n` refused with `PROTECTED_DEPENDENCY_NOT_BOUND` because a card's Source ref and the bound tuple spelled the artifact root differently. The terminal owner was affected too.
- **Admission points ask the phase oracle instead of re-deriving it** (v154 CR-01, 4 of 6 instances). v138, v142 and v153 shared one shape: an admission point accepted what `observe` refused after a spent round. Fixed points:
  - repair dispatch (`round_evidence.repair_dispatch_context`) refuses a card outside the oracle's repair selection;
  - `close-round --final` of a context-free repair reads the oracle's full `repair_preflight` before any gate, report or verifier;
  - `wave_driver.py prepare` and `codex_wave.py prepare` require the `repair-preflight` JSON as `--attempt-context` on an EFF guide's first pass.

  `tests/test_admission_parity_census.py` derives every subcommand of the eight lifecycle tools and fails on an unclassified one. The staged EFF-guide gate and `launch-outcome` remain recorded exceptions (G-416-Q1, Q2).
- **`prepare --decisions` is documented as the path of a JSON file mapping each card to a list of one-line strings**, as `wave_driver.py` reads it. `CLAUDE.md` and the delegated relaunch hint described inline JSON with string values.

### Changed
- **An EFF guide's first-pass `prepare` now needs `--attempt-context <repair-preflight JSON>`**, as `references/continuous-mode.md` already prescribed. A context-free repair that leaves out a dirty card now stops at its final close.

## [16.12.55] - 2026-11-30

Evidence: [`pragmatic-review-report-v155.md`](docs/audits/pragmatic-review-report-v155.md) (CR-01 landed, G-415), consumer-reported by travelio-creative; the D8-A consumer-chain cycle completion (G-413, G-414).

### Fixed
- **A same-guide repair round resumes as the next delivery round whatever its reports' `Delivery round` label says** (v155 CR-01). No tool derives the round: the report signer and the verifier each write it, and in a consumer's repair round both copied the previous round's `1 of 5`. `resume` took each attempt's position from the verification's label, so `observe` refused the repair's O(2) with "linked completed attempts do not cover ledger baseline + 1 through current cost", and no legal route was left. `round_close.attempt_rounds` now numbers chain links from the ledger baseline + 1. A new implementation report opens the next round, and a re-measurement keeps its round. The label keeps only its recorded bound. The Global-gate successor check and the resumed-act count use the derived numbers. Both layouts drive the consumer's shape through `observe` and `resume` (`tests/test_repair_round_label_e2e*.py`).

### Changed
- **Each consumer-chain matrix module runs one chain** (D8-A EFF-01 IMPL-1). The two-cell shards split into `tests/test_consumer_chain_e2e_7.py`..`_10.py` and `tests/test_delivery_flow_e2e_6.py`, and the census refuses a cell whose class is defined in another module. The slowest matrix module fell from 417 s to 255 s. The residual against the 150 s sizing is rejected until G-408 item 4, a chain-cell prefix state built once per layout (G-414).

## [16.12.54] - 2026-11-30

Evidence: [`pragmatic-review-report-v153.md`](docs/audits/pragmatic-review-report-v153.md) (CR-01 landed, G-412), consumer-reported by travelio-creative; and the D8-A precondition register G-411.

### Fixed
- **A target-IV replan that the phase oracle would refuse is refused at its first dispatch, before any reservation** (v153 CR-01). A re-card replan passed plan admission, prepare, every close, its implementation report and its verification, and only `observe` refused it, after a full round was spent. The guide's cards cited Sources of the head guide's dirty cards, and dirty cards must be repaired on their own guide first. `inner_redispatch.admit` now asks resume's own admission on a replan's first dispatch in a Goal package. The cycle-ledger scan compares plan identities, so the staged guide gate's check finds the ledger in layout `new` too. Regressions drive the consumer's re-card shape and a partial-card replan in both layouts (`tests/test_replan_admission_e2e*.py`).
- **The 16.12.53 release section is shaped under the add-a-shape rule** (G-411-Q1): `NO_CHAIN_SHAPE` reasons for v151, v152 and v153. The release gate had run before the changelog edit, so it could not see the missing entries. The coordinator's release check now runs `UnshapedConsumerReportTests` after that edit.

## [16.12.53] - 2026-11-30

Evidence: the D8-A consumer-chain cycle (`docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md` OP-01..OP-03; three verified rounds, verification heads [`…-0755`](docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261129-2325-verify-report-20261130-0755.md) and [`…-1107`](docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261130-0807-verify-report-20261130-1107.md); its closing outcome follows this release), [`pragmatic-review-report-v150.md`](docs/audits/pragmatic-review-report-v150.md) (G-407), [`pragmatic-review-report-v151.md`](docs/audits/pragmatic-review-report-v151.md) (G-409) and [`pragmatic-review-report-v152.md`](docs/audits/pragmatic-review-report-v152.md) (G-410), all landed.

### Added
- **The consumer-chain end-to-end matrix** (D8-A, G-391 option A). Twelve cells — six chain shapes (base, target-IV replan, discharge residue, landed, decision supplement, scoped outcome) in both artifact layouts — each run the real toolkit CLIs to the terminal step on a synthetic consumer repository, in `tests/test_consumer_chain_e2e*.py` and the `tests/test_delivery_flow_e2e*.py` shards. Each cell is logged against its declared steps. `unshaped_consumer_reports` refuses a consumer-reported release item that no cell cites. CLAUDE.md now says how to add a shape. A cell's repository lives outside the checkout, so the matrix runs from a checkout root of any depth. The whole-tree gate grew from about 200 s to about 360–420 s on this host; the per-module 150 s sizing (G-406) is measured by the cycle's closing outcome.

### Fixed
- **The facts route carries `## Carried target IVs`, and scoped outcomes replay past a repair head and in layout `new`** (v150 CR-01..CR-03). Found by the new matrix before any consumer hit them.
- **A multi-wave attempt final-closes as the union of its waves** (v151 CR-01, consumer-reported by travelio-creative). The no-writer-commit stop, the required readings, the handover's `--cards` and the Codex final readings now read every wave of the attempt. A card the plan marks `**Record-only.**` owns no file at that stop (CR-02), and a cardless integration wave is never handed to `prepare` (CR-03). A code card whose attempt committed nothing still refuses.
- **A dirty card whose every Source an admitted decision closed leaves the dirty set, whatever the decision word** (v152 CR-01, consumer-reported by szallas cr-v5). Before, only `discharged` released such a card, so a `landed` or `rejected` closure under abandoned planning left the cycle unable to reach `cycle_complete`. The card keeps its outcome, is never counted verified and refunds no round.

## [16.12.52] - 2026-11-29

Evidence: [`pragmatic-review-report-v148.md`](docs/audits/pragmatic-review-report-v148.md) (CR-01 landed, G-402;
the operator chose option B, "D1-B").

### Changed
- **The P1 targeted gate (`--commit-index --targeted-gate`) runs every test module when a staged path outside `docs/`
  is not a `.py` file, or is a package `__init__.py`** (v148 CR-01). It used to choose modules only by what tests
  import, so it never ran a test that reads, runs or fingerprints a staged file by path. Three P1 commits passed it
  and then failed their release gate (16.12.37, 16.12.43, 16.12.49). The modelled cost is +19.0 s per P1 commit on
  average. A staged set holding only `.py` files keeps the import-reach selection, and the release gate stays the
  backstop for those channels. `references/inline-repair.md` states the new rule. In a consumer repository, a P1
  commit that stages a file outside `docs/` other than a `.py` file now runs that repository's whole `tests/` suite.

## [16.12.51] - 2026-11-29

Evidence: [`pragmatic-review-report-v149.md`](docs/audits/pragmatic-review-report-v149.md) (CR-01 landed, G-401).
Reported by a consumer session at 16.12.50 and reproduced on a synthetic repository.

### Fixed
- **A repository using the `new` artifact layout can stage a guide or report that cites a CR, LCR or IV again** (v149
  CR-01, regression from 16.12.49's shared Source reader). Six sites opened the reader's folded identity
  (`docs/impl-guides/…`) as a physical path, so a file kept under `docs/plumbrule/` read as "not a readable file under
  the target root". Those six sites are the staged falsifiability reader (two of them), `round_close`'s
  continued-attempt read, two `round_evidence` reads and `wave_driver`'s first-pass feedback read. Every site now
  resolves through `round_close.artifact_file` (or `_committed_text`/`_blob_at` at a commit). A census refuses a new
  site that opens a lifecycle identity as a path, and regressions for the `new` layout cover the staged guide,
  implementation and verification routes and the target-IV first pass.

## [16.12.50] - 2026-11-29

Evidence: [`pragmatic-review-report-v147.md`](docs/audits/pragmatic-review-report-v147.md) (CR-01 landed, G-400),
which also closes [`pragmatic-review-report-v146.md`](docs/audits/pragmatic-review-report-v146.md) CR-01 (landed,
G-400). The operator admitted the opt-in form on 2026-11-29 (D10-A, G-399), reopening G-363 for it alone.

### Added
- **`round_close.py preflight --staged-gate` dry-runs the publication gate before commit** (v146 CR-01, v147 CR-01).
  Several report-cell rules ran only in the staged role gate, so a producer learned of a refusal only at commit time.
  The opt-in flag clones the target at HEAD into `TMPDIR`, stages the draft there, runs `lifecycle_gate_dispatch.py
  --execute` and names each failing test and its error. It fails closed when the gate does not answer, and the
  target's index, status and HEAD stay untouched. Plain `preflight` is unchanged and stays the cheap iterative check.
- **Every report producer runs its last preflight with `--staged-gate`**: the report-kit signer brief, the
  `launch-verify` and `launch-outcome` publication instructions, `references/report-draft-preflight.md` and
  `references/implementation-report-authorship.md`. An unsigned implementation draft is refused
  `REPORT_UNSIGNED_DRAFT` at the signer stage by construction; that is the one expected refusal there (G-400-Q1,
  coordinator default for operator review).

## [16.12.49] - 2026-11-29

Evidence: [`pragmatic-review-report-v144.md`](docs/audits/pragmatic-review-report-v144.md) (CR-01 landed, G-396),
[`pragmatic-review-report-v145.md`](docs/audits/pragmatic-review-report-v145.md) (CR-01 landed, G-397) and
[`pragmatic-review-report-v146.md`](docs/audits/pragmatic-review-report-v146.md) (CR-02 landed, G-398; CR-01 open for
the operator). Each was reviewed and repaired as a class (G-391).

### Fixed
- **Every lifecycle Source field is read in every written form** (v144 CR-01). 33 code-span-only Source reads and 4
  one-line Source readers read a bare, soft-wrapped or grouped Source as empty: a target-IV replan guide with
  `impl-guide`'s bare Source could not prepare its first wave, `resume` refused it and a wrapped class source escaped
  `class_card_errors`. One shared reader (`round_close.source_entries`, finding_guard's card reader for card refs) now
  serves every site, and an AST census refuses a new divergent read. A target-IV replan's first pass is
  `wave_driver.py prepare <guide> 1 <base> --execution-budget <request> --verification <head> --cards <wave cards>`.
- **A discharged row names every card one decision forecloses** (v145 CR-01). It names exactly one `verified` planning
  card plus every non-converging planning card (each `partial` or `failed`); every other planning card must be
  `verified`, and the sole-card one-ref case stays `partial`-only. The phase oracle releases each residue card at the
  first O(n) omitting the finding, keeping its outcome and refunding no round.
- **Shipped template rows match their header** (v146 CR-02). Three worked-example instances are fixed and a reader
  checks every template table's cell count and worked-sweep form.

## [16.12.48] - 2026-11-29

Evidence: the finding-class cycle — source
[`operator-findings-20261129-1105-finding-class.md`](docs/audits/operator-findings-20261129-1105-finding-class.md)
(OP-01..OP-03, G-391 "D8-C", defaults G-392), verifications `…-1114-verify-report-20261129-1515.md` and
`…-1536-verify-report-20261129-1700.md`, closing outcome
[`outcome-review-operator-findings-20261129-1105-finding-class-20261129-1717.md`](docs/audits/outcome-review-operator-findings-20261129-1105-finding-class-20261129-1717.md)
(all three achieved); two delivery rounds of five.

### Added
- **Findings name their class, not one instance** (OP-01). Every new `CR-`, `LCR-` or `IV-` row carries
  a `Class:` clause naming the broken invariant, a bounded sweep command and the instance count (or
  `Class: singular — {reason}`), with the population and its target in `Value at emission`. `references/finding-class.md` owns the rule; the five review skills and
  `impl-verify` templates carry classed rows, and `finding_class_errors` in `tools/report_preflight.py` refuses an
  unclassed, one-instance or count-mismatched row. Prospective: committed reports are not swept.
- **Cards and writers cover the whole population** (OP-02). A card citing a class finding lists every instance in
  `#### Scope` and carries the sweep and its target in the DoD; the writer re-runs the sweep and records
  `## Class sweeps` (`class_card_errors`, `class_sweep_errors`).
- **Verification proves the sweep catches a sibling** (OP-03). `impl-verify` step 2g re-runs the sweep, plants one
  sibling in a managed probe worktree and records `## Class negative controls`; a card is `verified` only when the
  value meets the target and the planted sibling raises it.

### Fixed
- **A no-run probe verdict may give its empty Reddened set a reason.** A `refused`, `skipped` or `restore-failed` row
  may write `none — {reason}`; a count, or a reason on a row that ran, still offends.

### Changed
- The delivery context ceiling is re-floored to 266,000 B (G-395, Mateusz D9-A).

## [16.12.47] - 2026-11-29

Evidence: [`pragmatic-review-report-v142.md`](docs/audits/pragmatic-review-report-v142.md) (CR-01 landed, G-393) and
[`pragmatic-review-report-v143.md`](docs/audits/pragmatic-review-report-v143.md) (CR-01 landed, G-394).

### Fixed
- **A new-layout package accepts the refs `finding_guard` prints** (v142 CR-01). `ledger-init` and `package-preflight`
  opened package-fact refs raw and compared raw strings, so a `docs/plumbrule/` package written with canonical
  `docs/audits/…` refs was refused. The facts now fold to the canonical identity and open through `artifact_file`; an
  unplanned ref is still refused.
- **The unadmitted-recovery fixture starts no automatic maintenance** (v143 CR-01). Git's detached auto-maintenance could
  repack between two `count-objects` readings and redden a byte-for-byte check under load; the fixture sets
  `maintenance.auto=false`, and the no-object-written check stays exact.

### Decided
- **Fix classes, not instances** (G-391, Mateusz D8-C, A, B): review briefs measure the whole class; the finding-class
  contract for the skills follows as its own cycle.

## [16.12.46] - 2026-11-29

Evidence: [`pragmatic-review-report-v141.md`](docs/audits/pragmatic-review-report-v141.md) (CR-01 landed, G-390).

### Fixed
- **The route for a product path outside an agent line is named** (v141 CR-01). `references/measurement-corrections.md`
  pointed at "the ordinary explicit scope repair", which nothing defined. It now names the existing D9-A adoption
  (`--integration-path P --integration-repair P=REASON` on `collect`, `close`, `close-round` and `launch-verify`),
  `references/implementation-report-authorship.md` describes it under `### A product path outside the agent line`, and
  `collect --diagnose` tells a collected named writer on a committed guide to use it instead of editing the guide.

## [16.12.45] - 2026-11-29

Evidence: [`pragmatic-review-report-v139.md`](docs/audits/pragmatic-review-report-v139.md) (CR-01 landed, G-389),
[`pragmatic-review-report-v140.md`](docs/audits/pragmatic-review-report-v140.md) (no finding; G-388, Mateusz D7-A).

### Fixed
- **A repair round's final close hands over every wave's collection** (v139 CR-01). A multi-wave repair closed wave by wave
  handed `launch-verify` only the last wave's `collect.json`, kept `--cards` and said the collections "already reach
  --integration-base", so the handed command refused for missing card receipts. The handover now lists every wave's
  collection in wave order, derived from the attempt's own run records, or names every earlier wave when a run is missing.

### Decided
- **The caretaker runs as `plumbrule-guardian`** (G-388): v140 found guardian detection by tmux name to be the recorded
  contract; from its next start the caretaker session uses that name in the primary checkout, with no toolkit change.

## [16.12.44] - 2026-11-29

Evidence: [`pragmatic-review-report-v138.md`](docs/audits/pragmatic-review-report-v138.md) (CR-01 landed, G-387).

### Fixed
- **A writer-free overlap between collections is ordered, not refused** (v138 CR-01). Waves prepared before the previous
  close (against `start-impl`'s rule) left collections whose bases fell before the previous reached head, and both
  `launch-verify`'s merge and the outcome ordering refused every order. They now admit the overlap only when every writer
  receipt is `no-op` and the overlapped range holds only lifecycle paths; writers with bytes, re-attributed receipts and
  product commits inside the overlap still refuse.

## [16.12.43] - 2026-11-29

Evidence: [`pragmatic-review-report-v137.md`](docs/audits/pragmatic-review-report-v137.md) (CR-01 landed, G-386).

### Fixed
- **No test can start a real `claude` or `codex`** (v137 CR-01). `close-round --final`'s readings step read the host
  model cache and, near its expiry, slept up to 600 s and ran a real headless `claude -p` from two stub-toolkit tests, in
  every full gate. The suite's entry point now puts refusing `claude`/`codex` stand-ins on `PATH`, isolates
  `CLAUDE_CONFIG_DIR`, and refuses a host CLI in-process by any spelling; a declared native probe
  (`tests.native_agent_cli`) admits the host CLI inside one block. `claude_models.capture` honours `CLAUDE_CONFIG_DIR`.

## [16.12.42] - 2026-11-29

Evidence: [`pragmatic-review-report-v136.md`](docs/audits/pragmatic-review-report-v136.md) (CR-01 landed, G-385).

### Fixed
- **An admitted evidence-only repair reaches its final close** (v136 CR-01). `references/report-draft-preflight.md` lets a
  repair whose cards are partial only for missing recordings re-measure with no product commit, but the final close refused
  "no writer commit". `repair-preflight --evidence-only` now binds that admission into the attempt context, and the final
  close of such a context runs its gate and required readings with zero writer commits; every other no-commit case still
  refuses, and contexts without the flag keep their exact bytes.

## [16.12.41] - 2026-11-29

Evidence: [`pragmatic-review-report-v135.md`](docs/audits/pragmatic-review-report-v135.md) (CR-01 landed, G-384).

### Fixed
- **The terminal owner sees and can read a decision admitted after a stop** (v135 CR-01). `resume` reported a held target
  closed by a post-stop decision in `closed_after_stop`, but the owner's task still listed it unresolved and its decision
  report was no bound source, so the owner refused to attest the stall. The instruction now states each such ref with its
  decision, the source tuple binds the decision report, and the terminal ledger records it in `## Closed after the stop`; the
  handover keeps its refs as at the stop and no observation is written.

## [16.12.40] - 2026-11-29

Evidence: [`pragmatic-review-report-v133.md`](docs/audits/pragmatic-review-report-v133.md) (CR-01 landed, G-382) and
[`pragmatic-review-report-v134.md`](docs/audits/pragmatic-review-report-v134.md) (CR-01 landed, G-383).

### Fixed
- **A kept-verdict cycle's closing outcome admits its Declared gate commit** (v133 CR-01). The outcome and terminal gap
  admitted only landed rows and inline-repair trailers, so every cycle resumed through a v129 kept-verdict act refused its
  own gate commit. The gap now admits exactly that commit, by full SHA, once an active committed verification first written
  after it binds the act; every other product commit still needs its own admission.
- **The terminal's independent owner can run its own read_source_command** (v134 CR-01). The command named the venv
  interpreter, a symlink whose real file lies outside the owner's sandbox read grant, so it exited 126; it now names the
  resolved interpreter, and the sandbox is not widened.

## [16.12.39] - 2026-11-29

Evidence: [`pragmatic-review-report-v132.md`](docs/audits/pragmatic-review-report-v132.md) (CR-01, CR-02 landed, G-381).

### Fixed
- **A terminal over a first guide plus a target-IV replan derives its early gaps** (v132 CR-01). The terminal handed its
  `--guide` to the gap deriver, which read it at each range head, so every range before the replan guide existed refused
  with `Git show refused`. The terminal now names no guide to the deriver; launch-outcome and launch-verify still name theirs.
- **A refused terminal launch or gap capture leaves no residue** (v132 CR-02), so a rerun of the same context or `gap`
  command no longer trips on a leftover directory or capture file.

## [16.12.38] - 2026-11-29

Evidence: [`operator-findings-20261128-2007-flat-role-directories.md`](docs/audits/operator-findings-20261128-2007-flat-role-directories.md)
(OP-01, OP-02; G-371 D4-A, D5-A at 20, D6-A; G-380 bound 5 to 10) and pragmatic reviews
[v127](docs/audits/pragmatic-review-report-v127.md) (G-376), [v128](docs/audits/pragmatic-review-report-v128.md) (G-377),
[v129](docs/audits/pragmatic-review-report-v129.md) (G-378), [v130](docs/audits/pragmatic-review-report-v130.md) (G-379) and
[v131](docs/audits/pragmatic-review-report-v131.md) (G-375).

### Added
- **Flat role directories** (Mateusz's D4-A, D5-A, D6-A). `tools/layout_census.py` lists a role directory with 20 or more
  direct files and no subdirectory, whatever the names, and one where two or more features (a name key on three or more
  files, after dropping role words such as `widget`, `screen`, `view`) cover at least half of it. `references/canonical-layout.md`
  judges a listed directory against the maintainer's rule, the declared structure, or the missing declaration, and proposes a
  grouping from name keys, otherwise by judgment; a writer adding a file to a listed directory records the tool's line as a
  deviation instead of appending silently.

### Fixed
- **A stopped multi-round cycle's terminal derives its gaps** (v127): the terminal reuses launch-outcome's gap deriver after
  probing the given collections, leaves no residue a rerun trips on, and the writer-union refusal names the differing paths.
- **Managed probes run once per verification** (v128): a Probe batch is declared once and each Probe results row cites its
  spec, read by one reader in draft preflight and the staged gate; the template forbids re-running to shorten a row.
- **An undeclared quality gate no longer wipes verified cards** (v129): a global-gate resumption act may keep the blocked
  report's verdicts and repair only dirty cards when quality gates alone read NOT RUN and the act binds the declared gate and
  its adding commit; a FAIL keeps the wipe.
- **A pre-admission block retried by a later report is no chain tip** (v130): observe, the chain-head preflight and progress
  no longer read a fork that resume never sees.
- **Preflight runs the staged card-cell readers, and card mappings pair by key set** (v131): a verification draft can no
  longer pass preflight and fail the staged gate on a faithful Evidence cell.

## [16.12.37] - 2026-11-28

Evidence: [`pragmatic-review-report-v126.md`](docs/audits/pragmatic-review-report-v126.md) (CR-01 landed, G-373) and
[`pragmatic-review-report-v125.md`](docs/audits/pragmatic-review-report-v125.md) (CR-01..CR-03 landed, G-374).

### Fixed
- **After a stall, a decision closing a target-IV replan's source IV keeps the stop** (v126 CR-01). Accepting a
  replan empties `open_target_ivs` and keeps the guide's Source IVs only as target refs, so the post-stop admission
  did not count them as held and `resume` refused a committed rejection of such an IV. The IVs the stopping O(n)
  targets are now held; a decision written before the stop, a row appended to an earlier report and an edit beside
  a new decision still refuse.
- **The Claude Code launch route is stated, not offered as a choice** (v125 CR-01). `references/runtime-execution.md`
  Step 1 and `start-impl` now name the generated Workflow scripts (`wave_driver.py prepare`, `report-kit`'s signer,
  `launch-verify`) as the only cycle launch route; a plain Agent-tool launch leaves no record a cycle reads.
- **A Goal written from the template opens its ledger** (v125 CR-02): one helper, `goal_source_roots`, reads bare
  and backticked `Source reports` at all four reader sites.
- **The target-cards refusal names what differs** (v125 CR-03), like its sibling refusal.

## [16.12.36] - 2026-11-28

Evidence: [`operator-findings-20261128-1253-conventions-and-pr-export.md`](docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md)
(OP-01..OP-03 achieved, [closing outcome](docs/audits/outcome-review-operator-findings-20261128-1253-conventions-and-pr-export-20261128-1842.md)),
[`pragmatic-review-report-v123.md`](docs/audits/pragmatic-review-report-v123.md) (CR-01 landed, G-368) and
[`pragmatic-review-report-v124.md`](docs/audits/pragmatic-review-report-v124.md) (CR-01 landed, G-369).

### Added
- **`pr-export`: a clean PR branch for a company repository** (OP-03, operator decision D2-A, G-366/G-367).
  `tools/pr_export.py` derives the Plumbrule paths to cut from the toolkit's own artifact-root and
  lifecycle readers. It builds a **local** branch from the base with product changes only, through a temporary index,
  writes commit messages without lifecycle IDs, refuses branch names carrying `codex`, `claude`, `chatgpt` or
  `openclaw`, reads changed paths literally and runs a leak scan (absolute home paths, evidence/session links,
  finding IDs). It prints what was cut, kept and warned about. The skill reviews exactly `<base>..<branch>`
  and pushes or opens a PR only on an explicit operator command, never with force.

### Changed
- **Conventions up front** (OP-01/OP-02, operator decision D1-A, G-365): writers get `references/convention-fit.md`
  through the worker brief before they code, and `impl-verify` checks per card for intent-revealing names,
  new unnamed inline literals and unshared repeats.

### Fixed
- **After a terminal stop, a ref outside the cycle no longer blocks resume or terminal** (v123 CR-01). Resume
  replays from the stopping row's committed snapshot; outside refs keep the stop, an own ref leaving through an
  admitted post-stop decision keeps it, and any other own change refuses by name without the observe hint.
- **A closing outcome measuring one finding on several Observables is readable** (v124 CR-01). Closing replay,
  scoped replay and recovery refused any repeated finding ref in `## Measurements`; `round_close.measured_classes`
  now gives each finding one class (its one non-achieved row, else `achieved`). An identical repeated row, one
  Observable with two classes and two non-achieved rows for one finding still refuse.

## [16.12.35] - 2026-11-28

Evidence: [`pragmatic-review-report-v122.md`](docs/audits/pragmatic-review-report-v122.md) (CR-01 landed, G-364).

### Fixed
- **A committed operator decision after a terminal stop no longer deadlocks the cycle** (v122 CR-01). After a
  stall, an operator rejecting the held target made `observe` refuse (no observation may follow a stop) and
  `resume` and `terminal` refuse (the stopping row no longer matched the live open set), so the cycle could be
  neither resumed nor attested at its tip. `round_close.py` now admits a live open set that differs from the
  stopping row only by held target refs (open target IVs, queued EFFs), each closed through a decision the
  canonical reader admits and first written after that row: `resume` stays blocked on the stop and reports
  `closed_after_stop`, and the terminal attests the stop. Nothing is recorded; every other post-stop change,
  including a ref entering the open set, still refuses.

## [16.12.34] - 2026-11-28

Evidence: [`pragmatic-review-report-v119.md`](docs/audits/pragmatic-review-report-v119.md) (CR-03 landed, G-363,
Mateusz "D2-A").

### Changed
- **Draft preflight refuses a Probe results payload the staged gate would refuse, with the gate's own message**
  (v119 CR-03). The canonical payload codec lived only in the gate's test module, so a verifier's own encoder
  (padding kept, non-ASCII escaped) passed its preflight and was refused by the staged gate afterwards, costing a
  whole protected rerun (measured once at 30 min; the fifth instance of the class). The codec now lives in
  `tools/report_preflight.py`, the gate imports it, and `draft_errors` decodes each Payload cell of an
  implementation or verification draft. Target equality and the replay at the report commit stay gate-only;
  committed reports are not re-read. This supersedes G-222 for this class.

## [16.12.33] - 2026-11-28

Evidence: [`pragmatic-review-report-v121.md`](docs/audits/pragmatic-review-report-v121.md) (CR-01 landed, G-361).

### Fixed
- **A target-IV replan guide's implementation report is no longer read as a verification** (v121 CR-01). Such a
  guide is named after its source verification, so the `*-verify-report-*.md` glob also matched the guide and every
  implementation report of it: after a committed repair report, `resume`, collect and every other reader of the
  head refused with "supplied verification has a committed successor" (measured on a consumer cycle's round 4 at
  16.12.32), and `inner_redispatch` amend and the continuation check refused the same way. `round_close`'s
  `_tracked` and `_head_texts` now admit a `*-<role>-*.md` match only when the path's last role token is that role;
  a real successor verification still refuses.

## [16.12.32] - 2026-11-28

Evidence: [`pragmatic-review-report-v120.md`](docs/audits/pragmatic-review-report-v120.md) (CR-01, CR-02 landed,
G-359, G-360) and [`pragmatic-review-report-v119.md`](docs/audits/pragmatic-review-report-v119.md) (CR-01, CR-02
landed, G-357, G-358).

### Fixed
- **A target-IV replan of a head that carries a below-floor IV is admitted again** (v120 CR-01). The replan's carry
  projection read the head's `## Carried target IVs` table raw, while the verification that accepted it had filed
  its low rows below the floor, so every such head blocked its replan and `observe`'s below-floor ban left no exit
  (measured on a consumer cycle at 16.12.31). The projection now subtracts the held below-floor set; an omitted
  at-floor carried IV still refuses.
- **An IV a downgrade makes target work leaves the held below-floor set** (v120 CR-02), so `observe` can name it
  and the retention rule no longer deadlocks against the v117 ban.
- `resume --outcome`'s reconcile refusal names `round_close.py observe` as the next step when the open set moved
  since the last observation, never after a stall stop (v119 CR-01).
- `lifecycle_gate_dispatch.py --help` names the four flags `--then-commit` requires (v119 CR-02).

## [16.12.31] - 2026-11-27

Evidence: [`tests-review-report-v4.md`](docs/audits/tests-review-report-v4.md) (CR-01..CR-04 landed, G-349, G-350),
the operator decisions G-351..G-355 (tests check behaviour only) and
[`code-review-report-v16.md`](docs/audits/code-review-report-v16.md) (CR-01..CR-04 landed).

### Changed
- **Tests check behaviour, never historical documents or another repository** (G-351..G-355). A lifecycle-content
  check reads one document per gate: the staged subject in the staged-role gate, otherwise the newest committed
  document of its role by its own minute stamp (`tests/gate_scope.py` `gate_document_subjects`); a newest document
  older than the rule skips by name and nothing falls back to an older one. Waiver maps, pre-rule floors, the
  guide-plan defect baseline, the five `test_asystent_*` modules, `tests/fixtures/asystent-round14/` and the
  `ASYSTENT_REPRO_ROOT` pass-through are gone; their behavioural tests run on synthetic input. The path ceiling
  reads the staged path, or product paths and the newest `docs/` name, with no ancestry exemption.
- **A read-only `round_close` replay asks Git each immutable question once** (code-review v16 CR-01..CR-04).
  `worker_terminal_record.read_scope()` and `scoped_read()` share full-SHA answers inside one `resume_machine` or
  recovery-subject read, never storing a refusal or a HEAD/index/worktree/ref read; `_committed_text` reads HEAD and
  the path's status from one `git status --porcelain=v2 --branch`; `context_packet._blob_at` reads an exact blob
  with one `cat-file --batch`; `outcome_measurement_recovery._physical` lists its candidates with one `ls-tree`.
- The suite starts bare `git` through `posix_spawn` on Darwin, and the corpus sweeps memoize their content-addressed
  reads (tests-review v4 CR-01..CR-04). The full gate fell from `Ran 6113 tests in 403.1s` at 16.12.30 to
  `Ran 5995 tests in 224.0s` before the `round_close` repairs; paired against an unpatched clone, those repairs cut
  the four slowest modules by 13-28 % in wall clock and 26-38 % in `git` processes.

## [16.12.30] - 2026-11-27

Evidence: operator findings [`operator-findings-20261126-0005-guardian-mode.md`](docs/audits/operator-findings-20261126-0005-guardian-mode.md)
(guardian mode), [`operator-findings-20261126-1719-guardian-unattended.md`](docs/audits/operator-findings-20261126-1719-guardian-unattended.md)
(unattended guardian start; IMPL-1 and IMPL-3 verified, IMPL-2's reader IV-01 follows under G-348) and
[`operator-findings-20261126-2225-canonical-layout.md`](docs/audits/operator-findings-20261126-2225-canonical-layout.md)
(canonical source layout, 4 of 4 cards verified); pragmatic reviews v108 to v116 and v118 (inline, P1 and one
two-card guide over v112 CR-02 and v113 CR-01, verified); tests-review v3 CR-01 and CR-02. v117 shipped first as the
16.12.29 hotfix and is merged here.

### Added
- **Guardian mode.** A `review-cycle` start-or-attaches one guardian session per toolkit root that answers toolkit
  questions and reports toolkit problems: Claude Code over `SendMessage` with Remote Control, Codex over `codex queue`
  with sender headers and thread naming (`references/guardian-mode.md`, with a `no guardian` opt-out).
- **Unattended guardian start.** `install.sh` registers folder trust for the toolkit root in Claude Code and Codex
  (`tools/guardian_register.py`), installs a read-only argv-validating wrapper outside every Codex workspace and one
  root-specific Codex `prefix_rule`; the Codex guardian spawns with `--disable hooks`.
- **Canonical source layout** (`references/canonical-layout.md`): a stack-neutral layout check wired into
  convention fit, `impl-guide` card placement, `learn-project` and `kickstart`.

### Fixed
- `resume` replays a verification that re-measures the implementation report its previous head verified, spending no
  delivery round (v118 CR-01).
- `references/untrusted-content.md` step 3 asks the operator only when the text would change the task or the reader
  cannot go on; steps 1 and 2 are unchanged (v116 CR-01). `guardian-mode.md` names the bounded-read rule (v116 CR-02).
- The generated delegated Workflow reaches the integrator when a lossy relay drops `CODEX-FINAL-END` (v116 CR-03);
  delegated close admits a corpus-sweep row run on the recorded interpreter (v115 CR-01); the writer-check runner and
  its checks start on the recorded interpreter (v113 CR-01); `round_close` and `codex_wave` keep the venv interpreter
  for their children (v110); `rebind` admits a binding-stage missing module and the binding dependency is imported
  before the paid exec (v111).
- `brain-memory` setup prints the Codex `/hooks` reminder only after a `hooks.json` write (v112 CR-01); the
  impl-verify Cost vector row shows the accepted form (v114 CR-01); a brace placeholder is no undated mapping literal
  (v109 CR-01); the CPU-burn and fixture-Git test reds are host-independent (tests-review v3 CR-01, CR-02).

### Changed
- `tools/concurrent_test_run.py` submits the longest recorded module first (v108 CR-01, G-310).

## [16.12.29] - 2026-11-27

Evidence: pragmatic review [v117](docs/audits/pragmatic-review-report-v117.md) `CR-01` and `CR-02` (P1, G-340, G-341),
a hotfix from 16.12.28 shipped ahead of the development branch's guardian work (now 16.12.30) at Mateusz's request
(G-344). Reported by the consumer session `cr-v4-cycle` (NOP Flutter): an observation that named three below-floor
IVs in its target subset promoted them silently, no verifier carried them, and the next observation refused the
clean repair verification with no route out.

### Fixed
- `round_close.py observe` refuses a new target subset that names an IV held below the package floor; committed
  history still promotes such an IV on replay (v117 CR-01).

### Added
- `round_close.py observe --demote <IV> --demote-reason <text>` returns an orchestrator-promoted below-floor IV that
  no verifier carried: it writes the next observation row and one correction block, validated together through the
  phase oracle, and spends no round (v117 CR-02).

## [16.12.28] - 2026-11-26

Evidence: pragmatic review [v107](docs/audits/pragmatic-review-report-v107.md) `CR-01` and `CR-02` (P1, G-304), a
hotfix from 16.12.27 shipped ahead of guardian mode at Mateusz's request. Reported by the consumer session
`cr-v4-cycle` (NOP Flutter): a round deadlocked after the implement-phase observation its own amend refusal demanded.

### Fixed
- `tools/inner_redispatch.py` `admit` no longer counts an `implement` observation recorded inside the same delivery
  round (costs unchanged) as a spent initial attempt, so a `feedback: initial` repair cycle and the next planned wave
  are admitted at an unspent cap (v107 CR-01).
- `amend` at an unspent cap names the next repair cycle instead of sending the operator to record an observation
  (v107 CR-02).

## [16.12.27] - 2026-11-25

Evidence: pragmatic review [v105](docs/audits/pragmatic-review-report-v105.md) `CR-01` to `CR-03` (inline, G-280 to
G-282), operator findings
[`operator-findings-20261125-1405-review-staleness.md`](docs/audits/operator-findings-20261125-1405-review-staleness.md)
`OP-01` and `OP-02` (guide `docs/impl-guides/operator-findings-20261125-1405-review-staleness-impl-guide-20261125-1444.md`,
2 of 2 cards verified, closing outcome achieved; Mateusz's D1-B and D2-B, G-283 and G-284), and pragmatic review
[v106](docs/audits/pragmatic-review-report-v106.md) `CR-01` (P1, G-285). Reported by the Flutter NOP session at
Mateusz's request: no code review ever flagged multi-thousand-line screens or inline spacing and font literals.

### Fixed
- `extended-code-review` and `redo-code-review` audit the head of the branch that receives their report; a report
  committed onto another head records `git diff --shortstat <audited commit> <that head>` as **Unreviewed range**
  (v105 CR-01, OP-01).
- Review area 16 sweeps `wc -l` over every source and puts every source over 1,000 LOC in one finding, instead of
  leaving a measured red flag as prose (v105 CR-02).
- Convention fit also checks every inline literal (a spacing, size, font size or colour) whose value a token or
  constant holds, in reviews and in `impl-verify` (v105 CR-03).

### Added
- Every `review-cycle` terminator report prints the newest code review's audited commit and `git diff --shortstat`
  from it to HEAD, marked `not an ancestor of HEAD` when it is off the line, or `none` (OP-02).

### Removed
- The prospective source-finding scope-floor sweep, which captured backticked Source refs with their backticks and had
  judged no guide since 2026-10-05; the reader and its round-17/18 tests stay (v106 CR-01).

## [16.12.26] - 2026-11-23

Evidence: pragmatic reviews [v102](docs/audits/pragmatic-review-report-v102.md) (guide
`docs/impl-guides/pragmatic-review-report-v102-impl-guide-20261121-1200.md`, 2 of 2 cards verified, closing outcome
achieved), [v103](docs/audits/pragmatic-review-report-v103.md) `CR-01` and [v104](docs/audits/pragmatic-review-report-v104.md)
`CR-01` (inline, G-278, G-279), and operator findings
[`operator-findings-20261122-1953-delegation-claude-cost.md`](docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md)
`OP-01` to `OP-05` with v104 `CR-02` (guide
`docs/impl-guides/operator-findings-20261122-1953-delegation-claude-cost-impl-guide-20261122-2304.md`). Reported by the
Flutter NOP, Szallas review-fixes and cpto_playbook orchestrators, and by Mateusz's delegation audit.

### Fixed
- The staged gate reads a target-IV replan guide through `resume`'s own admission before its commit, so a replan that
  leaves an emitted target IV uncarded, or a second replan of one head, is refused at commit time instead of forking the
  cycle's ledger after a full round (v102 CR-01). `impl-guide` Step 1 item 6 and the continuous-mode gate table say a
  target-IV replan cards an undecided IV instead of holding it (v102 CR-02).
- A closing outcome re-reads only the `landed` row of a target-lineage finding or of its root's own inline repair, so
  `resume` no longer refuses "measurements must cover exactly the source findings" over an older landed row (v103 CR-01).
- Capture counts a native Codex writer that spawned sub-agents as one terminal writer (the root's row); its child
  rollouts stay provenance (v104 CR-01).
- `close-round`'s `context` step stages its re-record and the commit step lands it, so a wave whose cards move context
  figures closes in one run (v104 CR-02).

### Changed
- `CLAUDE.md` moves its release history into `docs/current-state-history.md`, cutting the context every subagent loads
  by about a quarter (OP-01).
- The delegated integrator commits each card and runs its targeted tests only; card readings stay with `close-round
  --final` and the verifier keeps the verdict (OP-02).
- `workflow_codex.py status` names each workstream's state ("Luna still running", "result ready", "executor stopped
  before publishing", "state cannot be established"), and `references/implementation-report-authorship.md` documents
  rerunning the prepared `launch.workflow.js` as the recovery route (OP-03).
- A delegation usage reader counts each Workflow transcript message once and adds each run's Codex usage (OP-04).
- `impl-verify` names `wave_driver.py launch-verify` and says a bare `Agent(prompt)` ends
  `missing_admission_coordinate: accepted_model` (OP-05).

## [16.12.25] - 2026-11-20

Evidence: pragmatic review [v101](docs/audits/pragmatic-review-report-v101.md) `CR-01`, repaired inline and closed
`landed` (G-272); reported by the Spa.cz mobile API session (MR4 third review).

### Fixed
- `round_close.py report-author` refuses a `--draft` that holds no readable card outcomes (for example the facts JSON
  instead of the rendered draft) by naming that draft and its preflight error, instead of `REPORT_SIGNER_BELOW_FLOOR`,
  which said nothing about the input (v101 CR-01, inline). An interrupted protected verifier needs no new route: it is
  retried fresh against the same implementation report with a new nonce (`references/full-measurements.md`).

## [16.12.24] - 2026-11-20

Evidence: pragmatic review [v100](docs/audits/pragmatic-review-report-v100.md) `CR-01` (operator-confirmed `landed`,
targeted gate, G-271); reported by the Spa.cz mobile API session closing its MR4 third review on 16.12.23.

### Fixed
- `launch-outcome` names the committed physical paths of a `docs/plumbrule/` repository in the protected outcome
  owner's sources and `/outcome-review` instruction instead of folding them to `docs/audits/` and `docs/impl-guides/`,
  which do not exist there and made the owner refuse before reading anything (v100 CR-01; the same fold v99 CR-01
  removed from `launch-verify`).

## [16.12.23] - 2026-11-19

Evidence: pragmatic review [v97](docs/audits/pragmatic-review-report-v97.md) `CR-02` (repaired inline, G-267), `CR-01`
and `CR-03` (operator-confirmed `landed` fixes through the targeted gate, G-268); reported by the Spa.cz mobile API
session after its MR3 cycle on 16.12.22 and by the coordinator's own sweep. Also pragmatic review
[v98](docs/audits/pragmatic-review-report-v98.md) `CR-01` (operator-confirmed `landed`, targeted gate, G-269), reported
from the Spa.cz MR4 third review, and [v99](docs/audits/pragmatic-review-report-v99.md) `CR-01` (operator-confirmed `landed`,
targeted gate, G-270).

### Fixed
- `evidence_retention.py sweep` reads committed citations on every worktree's branch of the repository, not only the
  `--repo` checkout's own `HEAD`, so a closed run cited by reports on another linked worktree's branch is no longer
  removed whole as uncited (v97 CR-02). Until 16.12.23, a repository with one worktree per review branch could lose
  cited evidence to a sweep run from another checkout.
- A path that vanishes while the sweep classifies a live run no longer stops the sweep with exit 1; every other walk
  error still refuses (v97 CR-01).
- `report-kit`'s signer brief for a `--cards` repair lists only the cards its runs carry (v97 CR-03).
- `resume`'s target-IV replan `next_action` names the route: commit the new guide, then `prepare` its first wave;
  `package-preflight` is new-package intake only and is not owed on an IV replan (v98 CR-01).
- `launch-verify` names the committed physical paths of a `docs/plumbrule/` repository in the verifier's source tuple
  and `/impl-verify` instruction instead of folding them to `docs/impl-guides/`, which does not exist there and made a
  protected verifier refuse on exact-path identity (v99 CR-01).

## [16.12.22] - 2026-11-19

Evidence: pragmatic review [v96](docs/audits/pragmatic-review-report-v96.md) `CR-01`, repaired inline and closed
`landed` (G-266); reported by the Spa.cz mobile API session after closing its MR2 cycle on 16.12.21.

### Fixed
- `round_close.py resume` without `--outcome` no longer tells the operator to launch a closing outcome that is already
  committed: its `next_action` names the committed closing outcome reports and the `--outcome` rerun, so following it
  reaches `cycle_complete` instead of paying for a duplicate protected outcome session. Identity still comes only from
  explicit `--outcome` paths (v96 CR-01, inline).

## [16.12.21] - 2026-11-19

Evidence: pragmatic review [v95](docs/audits/pragmatic-review-report-v95.md) `CR-01`, repaired inline and closed
`landed` (G-265); reported by the Spa.cz mobile API session while closing its MR2 cycle on 16.12.20.

### Fixed
- The staged proxy-declaration reader no longer charges a closing outcome report for its source's undeclared
  `Read how` proxies: a table with a `Value now` column (an outcome's re-reading of its source, which outcome-review
  runs verbatim) is not an emission, while the outcome's own expected-effect rows are still read (v95 CR-01, inline).

## [16.12.20] - 2026-11-19

Evidence: pragmatic review [v94](docs/audits/pragmatic-review-report-v94.md) `CR-01` (repaired inline) and `CR-02`
(an operator-confirmed `landed` fix through the targeted gate), closed `landed` by G-263 and G-264; reported by the
Spa.cz mobile API session (cycles MR1 to MR4) on 16.12.18 and 16.12.19.

### Fixed
- `observe` and `resume` admit an IV replan guide's verification whose `**Source reports:**` names the guide's own
  Source (the previous verification report), as they already did for an EFF replan, so a cycle whose IV replan is
  verified clean reaches its closing outcome and `cycle_complete` instead of refusing `report Source reports differ
  from Goal roots` (v94 CR-01, inline).
- `close-round`'s per-agent stage step no longer fails with `git add` exit 128 when the writer already staged a
  deletion with `git rm`; paths neither indexed nor on disk leave the `git add` (v94 CR-02).

## [16.12.19] - 2026-11-19

Evidence: operator findings
[`operator-findings-20261118-1704-convention-fit-in-reviews.md`](docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md)
`OP-01` to `OP-04`, delivered by guide
`docs/impl-guides/operator-findings-20261118-1704-convention-fit-in-reviews-impl-guide-20261118-1704.md` in one round
(4 of 4 cards verified, no IV). Also pragmatic review [v93](docs/audits/pragmatic-review-report-v93.md) `CR-01`,
repaired inline and closed `landed` (G-260); reported by the Flutter NOP orchestrator on 16.12.18.

### Changed
- `references/convention-fit.md` is one shared, subject-neutral check (a card, a diff or a whole tree): code that
  restates an existing symbol, rebuilds a declared dependency's mechanism or follows a convention other than the
  repository's becomes a finding of the citing skill (`IV-nn`, `LCR-nn` or `CR-nn`) whose fix names the existing symbol
  or dependency. `impl-verify` 2f keeps its per-card rules (OP-01).
- `extended-code-review` applies the check to the whole project (OP-01); `latest-changes-review` Step 5 checks a diff's
  added code for convention fit against the whole repository instead of against its own file (OP-02);
  `redo-code-review`'s fresh audit applies it to the whole tree, byte-neutral (OP-03).
- `pragmatic-review` area 6 names a value or mechanism restated beside existing code or a declared dependency as a
  removal candidate (OP-04).

### Fixed
- `round_evidence.py capture --unadmitted` names the given and the derived round base when it refuses a wrong
  `--expected-base`; the derived base is the commit that added the guide, not the reservation (v93 CR-01, inline).
  `launch-verify`'s `missing card receipts` for an orchestrator-owned card admitted only through `--integration-repair`
  is unchanged: integration writers do not fill card receipts, and the route is the unadmitted-writer act (v93).

## [16.12.18] - 2026-11-18

Evidence: pragmatic review [v92](docs/audits/pragmatic-review-report-v92.md) `CR-01`, repaired inline and closed
`landed` (G-257); reported by the Flutter NOP orchestrator on 16.12.17.

### Fixed
- `close-round` plans no precommit, stage, commit or capture step for an agent whose capture the caller passes with
  `--capture`, so a prepared agent that was never launched (an orchestrator-owned card recorded through
  `round_evidence.py capture --unadmitted`) closes through `close-round --final` instead of failing at
  `precommit-agent-N` with no skippable route (v92 CR-01, inline).

## [16.12.17] - 2026-11-16

Evidence: pragmatic review [v91](docs/audits/pragmatic-review-report-v91.md) `CR-01`, repaired inline and closed
`landed` (G-256); reported by the Flutter NOP parity orchestrator on 16.12.16.

### Fixed
- `collect` no longer counts a path the integration owner adopted (`--integration-path` with `--integration-repair`)
  against the writer that produced it, so an adopted path that another agent of the wave owns closes the wave instead
  of refusing as an ownership overlap with no recovery; overlapping owned paths still refuse (v91 CR-01, inline).

## [16.12.16] - 2026-11-16

Evidence: pragmatic review [v90](docs/audits/pragmatic-review-report-v90.md) `CR-01` (guide
`…-v90-impl-guide-20261116-0925.md`, one card verified in one round, closing outcome achieved) and `CR-02` (inline,
G-254), on the coordinator's decisions G-254 and G-255.

### Fixed
- `launch-outcome` refuses a target ref that a committed decision closed after the latest `O(n)` until
  `--observation <commit>` names its committed `O(n+1)`, read with `resume`'s own first-write reader, so a closing
  outcome no longer launches, runs and is committed only for `resume` to refuse it as preceding its observation; a
  pinned head keeps working because the observation commit is named, not discovered (v90 CR-01).
- The worker protocol tells a worker to block on a backgrounded command with a foreground `until` wait and never end its
  turn while it runs, so a protected owner no longer ends its turn waiting on a background reading (v90 CR-02, inline).

## [16.12.15] - 2026-11-16

Evidence: pragmatic reviews [v88](docs/audits/pragmatic-review-report-v88.md) `CR-02` and
[v89](docs/audits/pragmatic-review-report-v89.md) `CR-01`, `CR-02` (guide `…-v88-impl-guide-20261116-0235.md`, three
cards verified in one round, every closing outcome achieved), on the coordinator's decision G-253.

### Fixed
- `launch-outcome` admits a lifecycle-gap commit that a committed, admitted `landed` row names as its `Delivery commit`,
  so an operator-confirmed fix committed the P1 way (`--commit-index --targeted-gate`, no inline bound, no trailer) no
  longer leaves its cycle without a closing outcome; every other untrailered commit in the gap still refuses (v89 CR-01).
- The report-kit signer brief carries `close-round`'s required readings verbatim, so the signer no longer paraphrases a
  result such as `(no stdout; exit 0)` into one preflight refuses (v89 CR-02).
- The remaining 19 test temporary directories under `tests/` take their place from the excluded work root, so no
  concurrent test module can show up in another's checkout-status comparison (v88 CR-02).

## [16.12.14] - 2026-11-16

Evidence: pragmatic reviews [v85](docs/audits/pragmatic-review-report-v85.md) `CR-01` (guide `…-v85-impl-guide-20261114-1831.md`,
verify clean), [v86](docs/audits/pragmatic-review-report-v86.md) `CR-01` (inline, G-243) and `CR-02`,
[v87](docs/audits/pragmatic-review-report-v87.md) `CR-01` (inline, G-249), and the operator findings
[convention fit](docs/audits/operator-findings-20261115-1059-convention-fit.md) `OP-01`..`OP-06` (guide
`…-v86-impl-guide-20261115-1059.md`, five cards verified; its verification's `IV-01` repaired as an operator-confirmed
fix), and [v88](docs/audits/pragmatic-review-report-v88.md) `CR-01` (inline, G-252). Released as one version on the
operator's decisions G-235..G-252. Driven by reviewer comments on the SPA and
Litoralul merge requests: delivered code reinvented logic outside the repository's conventions and libraries.

### Added
- A cycle that starts in a repository with no toolkit history first records a one-time repository inventory
  (`learn-project --inventory`, `references/repo-inventory.md`) in the toolkit-owned `docs/plumbrule/repo-conventions.md`:
  every dependency manifest with the capability each declared dependency already provides, framework components in use,
  the role-suffix census and where shared helpers and enums live. It never writes the team's `CLAUDE.md`, and every
  guide cites it (OP-03..OP-05).
- `impl-verify` 2f checks each attempted card's new code for convention fit (`references/convention-fit.md`):
  repository-wide conventions (naming with role suffixes, layering, framework configuration such as routes in
  configuration and existing cache and log pools), no duplicate of an existing enum, constant, helper or service, and
  nothing built from scratch that the repository or a declared library already provides (routing, rate limiting, clock,
  cache, ORM, validation, HTTP client, API layer, security, logging, notifications); each miss is an `IV-nn` (OP-06).

### Changed
- The `impl-guide` card records the existing symbol each new value or helper reuses and the search that found it
  (`Reuse:`, v86 CR-01), and the planner reads the dependency manifest and follows repo-wide conventions, never one
  module's own (v87 CR-01).
- `impl-verify` 3a turns a conflict or duplication, across cards or of repository code, into an `IV-nn` (v86 CR-02);
  2d reads `CLAUDE.md` or `AGENTS.md` and the files they import (OP-01).
- The shared `CLAUDE.md` template prefers the existing enum or constant before a new named one and reads how the rest
  of the repository solves the same thing (OP-02).
- A verification `IV-nn` below the package severity floor stays open and visible without blocking the floor terminator;
  an observation that names it in its target subset promotes it to target work (G-242, G-250).

### Fixed
- The fifteen changed-path `git diff --name-only` readers pass `--no-renames`, so a moved path keeps its source in every
  guard's set (it dropped out of the receiptless-card and context-budget guards) and a partial clone fetches no blobs
  for rename pairing; `--overlay-from-diff` refuses a moved path by name (v85 CR-01, G-236).
- Verification draft preflight refuses an `IV-nn` Severity cell outside critical, medium and low before publication,
  instead of letting `resume` stop on it after the commit (v86 verification IV-01).
- The delegated-run test fixture keeps its records root in the excluded work root instead of `tests/`, so a concurrent
  delivery-flow teardown no longer reads it as a toolkit checkout change and fails the whole-tree gate (v88 CR-01, G-252).

## [16.12.13] - 2026-11-14

Evidence: pragmatic review [v83](docs/audits/pragmatic-review-report-v83.md) `CR-01` with its round-2 repair of
`IV-01` (guides `…-v83-impl-guide-20261113-2219.md` and `…-v83-impl-guide-20261114-0732.md`, both verify clean), and
pragmatic review [v84](docs/audits/pragmatic-review-report-v84.md) `CR-01` (guide `…-v84-impl-guide-20261114-0951.md`,
verify clean). Released as one version on the operator's decisions G-228, G-230 and G-231.

### Fixed
- `tier.read_plan` reads one operator-bound agent entry of an immutable consumer guide, keyed by the SHA-256 of its exact
  bytes, as the cards it names when the line itself yields no card list, so the spa-24 round whose Agent 3 line reads
  `(in this order)` reaches a protected verification instead of refusing in `launch-verify` (v83 CR-01; reported by
  consumer session spa-24).
- The implementation report's wave-gate reader reads every agent entry's cards through the plan reader's one shared
  entry reading, so the bound entry is not cardless at preflight (v83 IV-01, round 2).
- The committed-report copy check reads which commits carry a report's blob from object IDs alone and runs every identity
  read under `GIT_NO_LAZY_FETCH=1`, so `round_close.py observe` on a `blob:none` partial clone fetches no blob instead of
  downloading the whole history; an unreadable history is refused by name (v84 CR-01; reported by consumer session
  "SPA mobile API — recenzja MR2–MR4"). A merge whose clean auto-merge produces exactly the report's bytes on a path
  neither parent held now counts as an occurrence of the blob (stricter, G-232).

## [16.12.12] - 2026-11-13

Evidence: pragmatic reviews [v81](docs/audits/pragmatic-review-report-v81.md) `CR-01` and
[v82](docs/audits/pragmatic-review-report-v82.md) `CR-01`, each repaired inline and closed `landed` (G-226, G-227).

### Fixed
- `round_evidence.py plan-admission` refuses an agent line of the wave whose cards read empty or whose tier is not
  single, naming the accepted line shape, so a guide that `prepare` and `declare` would refuse is caught while it is
  still editable instead of after its commit (v81 CR-01, inline; reported by consumer session spa-24).
- `round_close.py terminal --collect` reads a terminal owner's reply that is exactly one `json` fence as its JSON,
  so a valid `review-cycle-terminal-result-v1` result wrapped in a fence is collected instead of refused as non-JSON;
  prose outside the fence, two fences or another info string still refuse (v82 CR-01, inline; reported by consumer
  session "Flutter app UI finalization").

## [16.12.11] - 2026-11-12

Evidence: pragmatic reviews [v78](docs/audits/pragmatic-review-report-v78.md) and
[v79](docs/audits/pragmatic-review-report-v79.md), delivered by one guide in one round
([guide](docs/impl-guides/pragmatic-review-report-v78-impl-guide-20261111-2010.md); verification
[report](docs/impl-guides/pragmatic-review-report-v78-impl-guide-20261111-2010-verify-report-20261111-2323.md): 4 of 4
cards verified). Admitted by G-217 to G-220. Pragmatic review [v80](docs/audits/pragmatic-review-report-v80.md) `CR-01`,
repaired inline and closed `landed` (G-221).

### Fixed
- `wave_driver.py prepare` asks `declare`'s writer budget-scope question through the one shared
  `round_evidence.writer_budget_scope` before it commits a planned reservation, so a verification feedback passed
  without `--verification` is refused with no reservation left behind, and the refusal names `--verification` (v78
  CR-01).
- A planned relaunch whose `abandons` names a reservation a refused `prepare` left without a run directory is admitted
  at no cost when the records root holds no calls carrying that dispatch and no Claude Workflow transcript since the
  reservation launched its briefs; a native Codex launch whose run was deleted by hand stays unseen, as for the
  existing retry (v78 CR-02, G-217).
- The repeated planned-work refusal names the free `abandons` relaunch beside the repair cycle (v78 CR-03).
- `close-round` no longer imports the test package into its own process: `context_rerecord_targets` reads the
  re-record tool's `OUTPUTS` from its source, so the final gate records the real `git` and runs under the host gate
  lock, and a verifier's `gate-reuse` admits the close-round run instead of re-running the whole tree (v79 CR-01).
- `protected_runtime_record.py` binds the dispatch calls its `--launch-context` names when `--dispatch-calls` is
  not given, so a verifier running `impl-verify`'s documented admission command writes the
  `direct-protected-admission-v2` record the staged reader requires (v80 CR-01, inline).

## [16.12.10] - 2026-11-11

Evidence: pragmatic reviews [v75](docs/audits/pragmatic-review-report-v75.md),
[v76](docs/audits/pragmatic-review-report-v76.md) and [v77](docs/audits/pragmatic-review-report-v77.md), delivered by
one guide in one round ([guide](docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838.md); verification
[report](docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838-verify-report-20261111-1722.md): 5 of 5
cards verified). Admitted by G-207 to G-215; one integration repair of IMPL-2's tests by G-216.

### Fixed
- Verification draft preflight asks the measurement-check question `resume` asks, through the one shared
  `measurement_check_violation`, so a verification that omits an admitted measurement correction is refused before
  publication instead of passing preflight and then blocking `observe` (v75 CR-01).
- A dirty card's own-reader measurement correction is owed only by the verification that verifies that card;
  dependency and historical corrections are still owed by the next verification (v75 CR-02).
- The staged Evidence-cell reader dates a mapping cell by any span equal to the report's own commit and admits mappings
  beyond the guide's readings, so a protected verifier's report is committed byte for byte, with no transport edit
  (v76 CR-01).
- `resume` replays the closing reports of one verification head in root order, whatever order they were committed in
  (v77 CR-01), and an unnamed rerun of a named root that emits no finding may stay out of the explicit replay (v77
  CR-02).

## [16.12.9] - 2026-11-11

Evidence: pragmatic review [v74](docs/audits/pragmatic-review-report-v74.md) `CR-01`, repaired inline and closed
`landed` (G-206).

### Fixed
- A global-gate resumption act continues a `GLOBAL_GATE` stop on any verification of a guide, not only its first:
  `resume_global_gate` no longer refuses an act because an earlier verification of the same guide was accepted, so a
  same-guide repair round blocked on its global checks resumes as the act's contract says ("one act continues one
  blocked report, never one guide") (v74 CR-01, inline).

## [16.12.8] - 2026-11-10

Evidence: pragmatic reviews [v71](docs/audits/pragmatic-review-report-v71.md) and
[v72](docs/audits/pragmatic-review-report-v72.md), delivered by one guide in one round
([guide](docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045.md); verification
[report](docs/impl-guides/pragmatic-review-report-v71-impl-guide-20261109-2045-verify-report-20261110-1830.md): 2 of 2 cards verified). Integration repair of the round, closed `landed`:
[v73](docs/audits/pragmatic-review-report-v73.md) `CR-01` to `CR-05` (G-204, G-205).

### Fixed
- `wave_driver.py`'s `--final` no-writer-commit stop counts a card as a file owner only when its Scope names a file, so a
  final wave whose only card is an orchestrator-owned reading card scoped to a directory closes instead of ending
  `blocked — no writer commit` (v71 CR-01).
- `impl-verify` and `review-cycle` re-measure a card outside the attempted set only when it was `verified` and a file in
  its declared scope changed, as `accept_verification` admits, so a parked or decision-closed dirty card records
  `not checked` and `observe` no longer refuses the next observation (v72 CR-01).
- Five whole-tree gate modules (`test_report_content_contract_2`, `test_terminal_owner`,
  `test_outcome_measurement_recovery`, `test_wave_driver`, `test_delivery_flow_e2e`) are sharded by `TestCase` into
  sibling modules that reach the original by attribute, so the published gate passes on a throttled host within the
  unchanged 1,800 s module bound; every test, test body and staged reader selection is unchanged (v73 CR-01 to CR-05).

## [16.12.7] - 2026-11-05

Evidence: pragmatic reviews [v67](docs/audits/pragmatic-review-report-v67.md) and
[v68](docs/audits/pragmatic-review-report-v68.md), delivered by one guide in one round
([guide](docs/impl-guides/pragmatic-review-report-v67-impl-guide-20261105-1430.md); verification
[report](docs/impl-guides/pragmatic-review-report-v67-impl-guide-20261105-1430-verify-report-20261105-1805.md): 2 of 2 cards verified). Inline repairs closed `landed`:
[v69](docs/audits/pragmatic-review-report-v69.md) `CR-01` (G-201) and [v70](docs/audits/pragmatic-review-report-v70.md) `CR-01`
(G-202).

### Fixed
- `wave_driver.py launch-outcome` drops from the latest observation's exact target subset the refs a committed decision
  row closed, as `observe` and `resume` already do, so a closing outcome whose `O(n)` holds a target IV closed `landed`
  launches instead of refusing `latest O(n) has a non-empty exact target subset`; the effect-pending check reads the same
  reduced set (v67 CR-01).
- The delegated integrator and fix briefs name the one route that commits their worktree,
  `lifecycle_gate_dispatch.py --root <worktree> --commit-index --message-file <file> --path <path>`, and never
  `--execute --then-commit`, which cannot pass from an executor worktree (v68 CR-01).
- Tier honouring reads a launcher return's `CODEX-EXIT` as the generated pipeline does, one token per line, so a prose
  line opening with `CODEX-EXIT=0` before the verbatim wait output no longer refuses a delivered workstream as
  incomplete (v69 CR-01, inline).
- The staged report readers sweep the report corpus of the checkout the dispatcher binds as its target, not the toolkit
  checkout's own index, so a verifier staging its report in its own clone no longer sees every corpus sweep skip
  (v70 CR-01, inline).

## [16.12.6] - 2026-11-05

Evidence: pragmatic reviews [v65](docs/audits/pragmatic-review-report-v65.md) and
[v66](docs/audits/pragmatic-review-report-v66.md), delivered by one guide in one round
([guide](docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015.md); verification
[report](docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015-verify-report-20261105-1340.md): 3 of 3 cards verified).

### Fixed
- `wave_driver.py prepare` re-prepares a native run that reserved a dispatch but never launched: it renews the run's
  model evidence at the same reservation commit and spends no round, instead of refusing `dispatch already reserved`. A
  refused renewal leaves the run renewable; a run holding launch evidence still refuses (v65 CR-01).
- `retain` reads a Workflow-tool resume into the same transcript directory from the harness journal: a stage started
  again under the same key after its earlier start ended is that stage's next attempt, so `close-round` no longer refuses
  `needs exactly one completed transcript … found 2`. Concurrent starts and unkeyed journals still refuse (v66 CR-01).
- `claude_models.py refresh` prints one `CLAUDE_MODEL_REFRESH_WAIT` line naming the expiry before it sleeps inside the
  launch margin, instead of waiting up to 600 s silently (v65 CR-02).

## [16.12.5] - 2026-11-05

Evidence: pragmatic reviews [v63](docs/audits/pragmatic-review-report-v63.md) and
[v64](docs/audits/pragmatic-review-report-v64.md), delivered by one guide in one round
([guide](docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120.md); verification
[report](docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-verify-report-20261105-0940.md): 4 of 4 cards verified). The verification's `IV-01` (a missing test) is repaired inline and closed `landed` (G-198).

### Added
- `round_close.py resume` reads an optional `**Stall window:** K` package field from the Goal and its parent plan: the two
  must agree and `K` must be an integer of at least 2 (G-192), else resume refuses; the declared `K` replaces the default 2,
  so an operator budget amendment of the stall window lifts a stall stop as a raised round bound lifts BOUND (v63 CR-01).

### Fixed
- `launch-verify` drops a receiptless skipped, failed or blocked card from an explicit `--cards` selection as it already
  did from the derived one, so a zero-padded skipped row no longer refuses `missing card receipts` (v64 CR-02).
- `observe`'s "target or deltas contradict the recorded set" refusal names the refs outside the current set and the refs
  that left but are still held (v64 CR-03).

### Changed
- `tests/test_delivery_flow_e2e.py` is split into a `_2` shard (`test_full_flow` and `test_failed_card_no_bytes` move to
  `tests/test_delivery_flow_e2e_2.py`), so neither module runs near the runner's 1,800 s bound: 1,195.4 s and 273.5 s in
  the final integration gate (v64 CR-01).

## [16.12.4] - 2026-11-05

Evidence: pragmatic reviews [v53](docs/audits/pragmatic-review-report-v53.md), [v54](docs/audits/pragmatic-review-report-v54.md),
[v55](docs/audits/pragmatic-review-report-v55.md), [v57](docs/audits/pragmatic-review-report-v57.md),
[v59](docs/audits/pragmatic-review-report-v59.md), [v60](docs/audits/pragmatic-review-report-v60.md),
[v61](docs/audits/pragmatic-review-report-v61.md) and [v62](docs/audits/pragmatic-review-report-v62.md), delivered by one
guide in one round ([guide](docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215.md); verification
[report](docs/impl-guides/pragmatic-review-report-v53-impl-guide-20261104-1215-verify-report-20261105-0005.md): 17 of 17
cards verified). Inline repairs closed `landed`: v56 `CR-01` (G-178), v58 `CR-01` (G-181) and the verification's `IV-01`
(G-194).

### Fixed
- A root's closing outcome may also re-read that root's own inline-landed refs (named by an `Inline-repair:` trailer
  reachable from the report's adding commit); the exact-cover refusal keeps everything else (v53 CR-01). An outcome report
  passed after the drained queue is refused by name instead of crashing with `IndexError` (v53 CR-02).
- `evidence_retention.py sweep` frees a clean clone of the swept repository that a committed artifact names, even inside a
  run still kept, and the clean control clones whose source chain ends at such a clone (v55 CR-01, v60 CR-01).
- The delivery-flow e2e fixture lives under the excluded work root, so a killed run no longer leaves residue that fails
  `ruff format --check .` (v55 CR-02).
- Only a `--final` wave whose file-owning writers committed nothing stops `wave N: blocked — no writer commit`; a
  non-final zero-byte wave closes and collects its receipt (v57 CR-01).
- Plan admission refuses two agents of one wave that claim one path, before any writer launches (v61 CR-01).
- `launch-verify` normalises a report's card spelling (`IMPL-01` against `IMPL-1`) before dropping receiptless skipped,
  failed or blocked cards (v56 CR-01, inline).
- The native writer brief no longer names the deleted importer closure as the full gate's scope (v58 CR-01, inline).
- Memory: both evergreen measures read the vault's three date notations; the session-quality lint admits
  `implementation/verified` and `configuration/deployed`; RECALL loses its stale size constant and its description of the
  vault archived on 2026-09-16, and its `snapshot_date` comparison binds only while the field exists; `memory-curate`
  Phase 1 rebuilds `## Recent` alone; `memory-curate` and the README point at `brain-memory` for the vault resolution
  (v59 CR-01..CR-05, v62 CR-01..CR-03).

### Added
- `python3 tools/workflow_codex.py toolchain-rules --program <path> [--program <path> ...]` writes
  `${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules`, one allow rule per declared program, refusing a
  non-executable program and leaving an identical file untouched (v54 CR-01).

### Documentation
- The on-demand authorship reference says that omitting the three executor flags prepares a deliberate native writer
  (v54 CR-02).

## [16.12.3] - 2026-11-04

Evidence: [pragmatic review v52](docs/audits/pragmatic-review-report-v52.md), both findings repaired inline and closed
`landed` by G-168 ([register](docs/audits/operator-decisions-20261104-0950-v52-inline-landed.md)) under operator decision
G-166 ([register](docs/audits/operator-decisions-20261104-0850-codex-toolchain-escalation.md)): a delegated Codex writer
runs the Flutter/Dart toolchain by per-command escalation.

### Fixed
- A delegated Codex writer brief tells the writer to run a program the host execpolicy file
  `${CODEX_HOME:-~/.codex}/rules/plumbrule-toolchain.rules` allows (such as `flutter` or `dart`) directly as the whole
  shell command, with the shell tool's workdir, never after `cd … &&` and never through the Test scope runner, whose
  child stays sandboxed; where the repository pins a toolchain version, it calls that version's absolute path. On an
  Intel macOS host Codex's seatbelt denies the `machdep.cpu.*` sysctls the Dart VM reads, so without the rule every
  Flutter/Dart command failed (v52 CR-01).
- A refused command that writes a card's delivered bytes (a capture or golden refresh, a code generator) ends the card
  `IMPL-n: FAILED — sandbox refused <command>`, never `OK` over bytes nobody refreshed (v52 CR-02).

### Operator setup
- The rules file is host configuration, not toolkit-installed: a `prefix_rule(pattern=["<program path>"],
  decision="allow")` line per toolchain program, in `~/.codex/rules/plumbrule-toolchain.rules`. Codex reads rules at
  launch, so prepare a fresh run after changing them.

## [16.12.2] - 2026-11-04

Evidence: [pragmatic review v50](docs/audits/pragmatic-review-report-v50.md) (`CR-01`, `CR-02`) and
[pragmatic review v51](docs/audits/pragmatic-review-report-v51.md) `CR-02`, admitted by G-164
([decision register](docs/audits/operator-decisions-20261104-0130-v50-v51-admission.md)) and delivered by one guide in
one round ([guide](docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md)). v51 `CR-01` shipped in
16.12.1.

### Fixed
- `round_close.py report-kit`'s signer brief names the facts schema the renderer reads: `mechanical-report-v1` with
  role `implementation`, rendered by `round_close.py draft`. A signer that wrote v1 facts could not carry the
  `## Superseded report` section a same-attempt successor needs (v50 CR-01).
- `repair-preflight --parked`'s refusals name the decision-register column each reads (`Gate / card ref`,
  `The exact question`, `Re-test command`) instead of saying only that the row parks nothing (v50 CR-02).
- The no-delivery hint of a delegated workstream states when its `prepare --cards … --decisions` relaunch is admitted
  (the wave's first, planned dispatch), and at the internal redispatch cap tells the orchestrator to report the card
  undelivered and repair it in the next delivery round (v51 CR-02).

## [16.12.1] - 2026-11-04

Evidence: [pragmatic review v49](docs/audits/pragmatic-review-report-v49.md), admitted by G-162
([decision register](docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md)) and delivered by one
guide in one round ([guide](docs/impl-guides/pragmatic-review-report-v49-impl-guide-20261104-0045.md)), and
[pragmatic review v51](docs/audits/pragmatic-review-report-v51.md) `CR-01`, repaired inline and closed `landed` by G-165
([register](docs/audits/operator-decisions-20261104-0530-v51-cr01-inline-landed.md)). The 16.12.0 closing
outcomes owed under G-161 are measured: every root of both packages and the v47 `landed` row read `achieved`.

### Fixed
- The `add exactly one deviation line` refusal for an implementation report already committed when its
  `capture --unadmitted` act was recorded now names the legal edit: write a same-attempt successor report through
  `round_close.py draft` with a `## Superseded report` section ("This report supersedes `<old>` for the same delivery
  round and attempted card subset."), signed and published like any report. A draft or staged-new report keeps the
  plain refusal, since it can still take the line.
- A launched writer brief no longer leaves `references/untrusted-content.md`'s ask-and-wait step in force for a writer
  with no conversation to wait in: it quotes such text under `Deviations` and continues, and a report's Handoff
  `Next` line is named as the orchestrator's route, never the writer's scope. A repair writer reading its feedback
  report's `/start-impl` line stopped with `DELEGATED_NO_DELIVERY` (v51 CR-01).

## [16.12.0] - 2026-11-03

Evidence: two deliveries, both verify clean. The first delivered five roots in one guide: the
[unadmitted-writer recovery source](docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md) (OP-01..OP-05)
and pragmatic reviews [v43](docs/audits/pragmatic-review-report-v43.md), [v44](docs/audits/pragmatic-review-report-v44.md),
[v45](docs/audits/pragmatic-review-report-v45.md) and [v46](docs/audits/pragmatic-review-report-v46.md)
([guide](docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md), 13 cards,
two rounds). The second delivered [pragmatic review v48](docs/audits/pragmatic-review-report-v48.md)
([guide](docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md), one card). [Pragmatic review v47](docs/audits/pragmatic-review-report-v47.md)
was repaired inline and closed `landed` by G-158. Released on the operator's instruction before the closing outcomes,
which stay owed (G-161).

### Added
- `round_evidence.py capture --unadmitted <decision path#row>` recovers a card whose bytes are committed and gated but
  whose writer left no record. It needs a committed operator decision row that names the cards and commits, and its
  optional `Adopted paths` cell lists `path=reason` entries beyond the cards' Scope (G-157). The route refuses by name
  outside its act, range, scope and role, before it writes anything. The round base must be an ancestor of, or equal
  to, the first parent of the act's first commit, so interleaved writer runs are captured (G-159). The implementation
  report states an `unadmitted-writer` deviation for each recovered card, and its staged gate refuses a report that
  does not. `progress`, `resume` and the terminal print the deviation. A recovery spends no delivery round, and a
  recovered card closes by the ordinary verdict.

### Changed
- `missing card receipts` names the ordinary routes first (capture the writer, `capture --lost`, repair the card) and
  the recovery last, as a last resort that needs an operator decision row.
- `wave_driver.py` `judgment_tier_fields` reads each attempted card's tier from the execution plan's agent line, through
  the reader `prepare` uses, not from the card's `**Reasoning tier:**` line. A consumer guide whose card lines carried a
  rationale passes `launch-verify` again (v48).

### Fixed
- An executor act's Delegation scope cell that is not exactly `economy` or `economy+standard` is refused by naming the
  cell (v43 CR-01).
- The missing `execution_budget` refusal names the section that holds its request (v43 CR-02).
- `progress` prints the toolkit's version, never the target repository's (v43 CR-03).
- `evidence_retention.py sweep --repo X`, `list` and `prune --repo X` read X's work-root roots, not the working
  directory's (v44 CR-01). A prune against an upstream ref that does not exist names `--upstream` (v44 CR-02).
- A delegated workspace left with uncommitted paths is refused with its three routes named (v45 CR-01). `claude_models.py
  refresh` no longer asks for another `refresh` when `claude` exited 0 without a fresh catalogue (v45 CR-02).
- `evidence_retention.py close` without a complete cycle names the operator's hand-written close line (v46 CR-01).
- `brain-memory/setup/doctor.sh` resolves its own directory physically (`pwd -P`), so a session-quality check run through
  an installed skill symlink reads the toolkit repository (v47 CR-01).

## [16.11.1] - 2026-11-02

Evidence: [pragmatic review v42](docs/audits/pragmatic-review-report-v42.md), two delivery defects measured during
16.11.0, closed `landed` by G-154 ([decision register](docs/audits/operator-decisions-20261102-2056-v42-landed-patch.md)). The 16.9.0 closing outcomes
G-124 and G-128 left owed are closed by operator decision G-152
([register](docs/audits/operator-decisions-20261102-1723-g124-g128-closing-outcomes-closed.md)), not claimed achieved.

### Fixed
- The final `close-round` handover of a later wave's first attempt, closed without `--collection`, no longer claims its
  collections reach `--integration-base` or hands that wave's `--cards`. Run as handed, its `launch-verify` refused
  `missing card receipts` for every earlier wave's card. It now names the earlier waves whose close-round `collect.json`
  to add as `--collection` and leaves `--cards` out, since `launch-verify` reads the attempted cards from the report. A
  repair attempt keeps its `--cards` and its handover sentence. Nothing is derived from the records root.
- `launch-outcome`'s missing-collection refusal and `resume`'s next action ask for the close-round `collect.json` of
  `--guide`'s own waves, not every wave of the cycle: an IV replan's predecessor rounds belong to another guide and are
  refused.

## [16.11.0] - 2026-11-02

Evidence: [pragmatic review v38](docs/audits/pragmatic-review-report-v38.md) (root 1),
[pragmatic review v37](docs/audits/pragmatic-review-report-v37.md) (root 2) and the
[learning ingest](docs/audits/operator-findings-20261101-0941-learning-ingest.md) (root 3), delivered by one guide in
two rounds ([guide](docs/impl-guides/pragmatic-review-report-v38-impl-guide-20261101-0950.md)); then
[pragmatic review v40](docs/audits/pragmatic-review-report-v40.md) and [v41](docs/audits/pragmatic-review-report-v41.md),
delivered by a second guide in one round ([guide](docs/impl-guides/pragmatic-review-report-v40-impl-guide-20261102-0915.md)).
Both verification chains are clean (11 of 11 and 7 of 7 verified). Every closing outcome is achieved, including the
inline `landed` row of v39.

### Added
- One project work root, `<primary checkout>/.plumbrule/tmp.noindex/`, excluded through the repository's own
  `info/exclude`: `evidence_retention.py root <kind> [<owner>]` resolves it, and every persistent worktree, clone,
  scratch directory, records root and new evidence run lands there by default. The protected-output boundary admits it,
  and the install budget skips it. The legacy `~/.local/share/plumbrule` roots are only read and pruned, never moved.
- `evidence_retention.py sweep`: one conservative sweep of the work root and the legacy roots (retention `prune`,
  `git worktree prune`, integrated `worktree-wf_*` branches and clean worktrees of closed runs). It keeps foreign runs,
  unattributed runs, other repositories' worktrees, this session's checkout, held, dirty and borrowed-from checkouts,
  and names every kept item with its reason. `/session-wrap-up` runs it dry, then applied.
- Every cycle's terminator report ends with one yes/no `/session-wrap-up` question.

### Changed
- The sweep classifies in seconds, not tens of minutes: the process table is parsed once into held directories, a
  clone's source-tip refs and repeated objects cost no containment query, and `sweep` measures bytes only for what it
  removes. A real dry sweep took 69.85 s (52 min 29 s before). A wrap-up classifies twice, without a separate `list`.
- The conditional divergent-ledger and combined-projection paragraphs moved from `review-cycle/SKILL.md` to
  `references/divergent-ledger-dispatch.md` (47,397 B, 603 B under the target).

### Fixed
- An executor act survives a context continuation: a launch record from a session continued from the act's session
  (proved through the transcript's `isCompactSummary` link, read as JSONL split on newlines only) keeps the act.
- `launch-outcome` derives a gap made of `Inline-repair:` commits the guard admits.
- A single card base keeps the integration gap's base in writer provenance.
- The closing-outcome resume refusal names `--outcome-accounting` and its schema.
- `launch-outcome` binds a bare or code-span `Impl guide` field (v39 CR-01, inline).
- `resume` replays a pre-verification observation by commit order, whatever its Phase label, and an observation on a
  replaced head's guide is admitted until the ledger names the replan guide (v41; the Litoralul Flutter consumer's
  blocked replan).
- No sweep or prune removes a checkout that a surviving checkout borrows its objects from.

## [16.10.0] - 2026-10-31

Evidence: [operator findings](docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md) (root 1) and
[pragmatic review v33](docs/audits/pragmatic-review-report-v33.md) (root 2), delivered by one guide in two rounds
([guide](docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md)).
The verification chain is clean (5 of 5 verified). The closing outcomes of both roots are achieved, and so are those of
the four inline `landed` rows (v34, v35, v36, round-1 IV-01).

### Added
- Inline repair (`references/inline-repair.md`): the orchestrator commits a one-hunk IV/EFF fix or one missing test
  itself, through `lifecycle_gate_dispatch.py --commit-index --inline-repair`. The fix must sit inside a bound the
  guard checks, pass a targeted gate, and differ before and after its commit. An eight-cell `landed` row closes it. A
  fresh verification re-measures the cards it touched, and the closing outcome re-reads the row. The targeted gate
  reaches test modules that import a staged module or load it from its file. The inline form refuses a staged Python
  file that no test reaches.
- `--commit-index --targeted-gate` (P1): integration-owner patches and operator-confirmed `landed` fixes run the same
  targeted gate, without the bound.

### Changed
- Opus 5.5 runs at `high` on every route outside planning: the protected verifier, the outcome owner, the report signer,
  the `high`-tier writer, reviews, synthesis and the terminal owner. The judgment floors, `launch-verify`,
  `launch-outcome` and `report-kit` follow. A retained owner admitted at `max` stays readable.
- Both planning variants (`/operator-brief` and `/impl-guide` owners) resolve Opus 5.5 at `max`, and no other route
  does.

### Fixed
- A `php -r` reading that calls `preg_*` is a proxy reading and must declare itself (v33 CR-01).
- An outcome-accounting proof that cites the cycle ledger survives the observation that admitted it (v33 CR-02).
- The fix-stage brief replaces the executor attribution and never carries both (v34 CR-01, inline).
- A launcher header reads `CODEX-EXIT` as one token, so relayed prose that mentions it is not ambiguous (v35 CR-01,
  inline).
- `round_close.py resume` reaches `cycle_complete` after the closing passes owed over inline `landed` rows: the closing
  replay requires naming only a queued root or effect source (v36 CR-01, inline).

## [16.9.0] - 2026-10-29

Evidence: pragmatic reviews [v22](docs/audits/pragmatic-review-report-v22.md) to
[v32](docs/audits/pragmatic-review-report-v32.md), delivered by three guides. Each guide's verification chain is clean.
Part 3 was closed by hand
([decision register](docs/audits/operator-decisions-20261029-0350-part-three-closure.md)). The closing outcomes of
parts 2 and 3 are owed and not claimed achieved (G-124, G-128).

### Fixed
- `launch-outcome` takes its captures from `--collection` or `--capture` (G-105), and the closing observation runs at the
  outcome commit (G-106). Scoped reuse reads each card's scope from the guide that owns it.
- Consumer routes under `docs/plumbrule/`: `launch-verify` hands `collect` the physical verification path, `report-kit`
  lists cards from the attempt context, a repair brief names its measurement-repair supplement by its physical path, and
  `inner_redispatch.protected_hunt` reads its source tuple through `committed_artifact_path`, so a closing outcome
  launches.
- `launch-outcome` derives the lifecycle gaps between rounds itself, and each launch-verify final capture owner carries
  its head. Hand-built gap collections and duplicate-owner refusals are no longer needed.
- A committing fix stage re-runs the corpus sweep at its own final commit (IV-01).

### Removed
- A non-final `close-round` no longer clones or runs an integration lane; it ends after `close`.
- Wave relation 1 (a card's test imports a module another agent owns) and its import derivation.
- Per-card delegated admission: a workstream is admitted whole or refused whole, and its corpus-sweep row is judged once
  at its final commit. A partial admission no longer stops `close-round --final` before its gates.
- The executor-FAILED `Fixed-by` refusal and the `--remeasured-failure` route. The fix stage still starts on a declared
  failure.
- The per-card table-shape, measurement and commit-shape refusals over the integrator table.
- The pre-integration capture. Integration captures anchor at the wave base.

### Changed
- One standard/default author drafts, decides and signs every implementation report.
- Each test module runs under its own `TMPDIR`, removed when the module exits.

## [16.8.3] - 2026-10-26

Evidence: [pragmatic review v21](docs/audits/pragmatic-review-report-v21.md), reported by the SPA mobile cycle and
the asystent-2 consumer, closed `landed` by G-112
([decision register](docs/audits/operator-decisions-20261026-1135-v21-landed-patch.md)).

### Fixed
- An observation can follow a closing outcome that emitted `EFF-nn` findings. `resume` skipped the closing-outcome
  replay before any observation whose entered set held an EFF, and `_entering_accounting` admitted only a scoped
  report's EFF, so `observe` refused `entering subject needs explicit IV finding evidence`. The skip now applies only
  to a scoped report's EFF; a replayed closing report's EFF passes the same `Mode`, cost and subject checks. Measured
  on SPA's O(6): exit 0 with its seven closing EFFs entered, and `resume` after it reaches `effect plan`.
- A bound verifier admission in a `docs/plumbrule/` repository no longer refuses its canonical source tuple:
  `protected_runtime_record._dispatch_binding_errors` reads it through `context_packet.committed_artifact_path`, the
  resolver 16.8.1 introduced. Measured on asystent-2's I0b-1 binding: no error.

### Known issues
- An effect-replan guide whose `Source` is a scoped outcome report cannot be resumed: `resume` does not know its
  predecessor verification head (16.9.0). Where the closing outcome re-emits the scoped subjects, close the scoped
  EFFs `rejected` as superseded.
- `scoped_scope_changes` reads a covering card's scope from the current guide by bare card number (16.9.0).

## [16.8.2] - 2026-10-26

Evidence: [pragmatic review v20](docs/audits/pragmatic-review-report-v20.md), reported by the asystent-2 consumer
on 16.8.1 and closed `landed` by G-110
([decision register](docs/audits/operator-decisions-20261026-0925-v20-landed-patch.md)).

### Fixed
- `wave_driver.guide_readings` reads the committed reading lead `` `ref` — From the checkout root run `cmd` ``, which
  has no colon after the lead. asystent-2's I0a and I0b-1 guides use it, so `final_readings` returned nothing and the
  required readings of a re-derived verification could not be produced. Prose without a backticked command stays
  unread. Measured on the consumer's I0a guide: six readings derived, all exit 0, and every result matches the
  committed report.

## [16.8.1] - 2026-10-26

Evidence: [pragmatic review v19](docs/audits/pragmatic-review-report-v19.md), reported by the asystent-2 consumer
after the 16.8.0 release and closed `landed` by G-108
([decision register](docs/audits/operator-decisions-20261026-0820-v19-landed-patch.md)).

### Fixed
- A repository whose lifecycle artifacts live under `docs/plumbrule/` can launch a protected verification again.
  `launch-verify` binds canonical `docs/impl-guides/…` identities into the protected source tuple, and
  `launch_preconditions.assert_verifier_readiness` and `context_packet._blob_at` read that tuple straight from Git,
  so the launch refused at `preflight` and, behind it, at `payload`. Both readers now read through
  `context_packet.committed_artifact_path`: the exact path when it is committed, else its `docs/plumbrule/` twin.
  The tuple, the instruction and the binding keys are unchanged. Measured on the consumer's own I0b-1 inputs, its
  `launch-verify` now ends `ok` with all 11 steps `ok`.

## [16.8.0] - 2026-10-26

Evidence: the [EFF decision closure and refused workstream](docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md)
report as the cycle's one root (OP-03 reported by asystent-2 before planning), its
[guide](docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242.md),
its protected [verification](docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242-verify-report-20261026-0311.md)
(3 of 3 cards verified in delivery round 1 of 5) and its closing
[outcome review](docs/audits/outcome-review-operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-20261026-0343.md)
(every effect achieved). `round_close.py resume` reports `cycle_complete: true` for this cycle.

### Fixed
- The phase contract has a decision closure for an `EFF-nn`: a committed `rejected`, `discharged` or `landed` row
  closes a queued effect finding at the first observation that omits it, through the existing decision-closure reader
  (`TargetIVDecisionClosure` now admits `EFF-` refs). `resume` over the 16.7.0 chain reaches `cycle_complete: true`;
  an EFF with no row, or with a row the canonical reader refuses, stays pending.
- `wave_driver.py close` / `close-round` without `--cards` drops a wholly refused delegated workstream's capture from
  the `collect` union, selects the remaining workstreams' cards and records the refused cards as not admitted
  (status `partial`); `tests/test_delivery_flow_e2e.py` drives the path.
- `report_preflight.receiptless_cards` exempts an uncollected `blocked` card from receipt coverage, as it does a
  `failed` one, so `launch-verify` no longer refuses a report whose blocked cards no writer collected.
- `tests/test_brain_memory_contract.py`'s bounded-retrieval test no longer depends on the wall clock
  ([pragmatic review v18](docs/audits/pragmatic-review-report-v18.md), closed `landed` by G-104).

### Known issues (queued for 16.9.0)
- `launch-outcome` without `--collection` does not carry an integration-owner path the wave collection adopted; pass
  the wave's recorded collections with `--collection` (G-105).
- `round_close.py observe --outcome` refuses when the closing outcome review is the HEAD commit; commit anything in
  between (G-106).

## [16.7.0] - 2026-10-25

Evidence: the [end-to-end delivery-flow gate](docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md),
[evidence retention and cleanup](docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md),
[pragmatic review v10](docs/audits/pragmatic-review-report-v10.md) (consumer blocks from DIX and asystent-2) and
[cleanup marker and waves root](docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md)
reports as the cycle's four roots, its [guide](docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md)
and its protected verifications [1639](docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135-verify-report-20261024-1639.md)
(blocked at the global gate) and [2150](docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135-verify-report-20261024-2150.md)
(13 of 13 cards verified). All four roots have closing outcome reviews: every effect achieved except root 1 OP-03, whose
16.6.0 inputs were deleted; its `EFF-01` closed `landed` (G-68, G-96). Defects found while delivering went through
pragmatic reviews v11..v17 into this version and closed `landed`. Released by operator decision G-97.

### Added
- `tests/test_delivery_flow_e2e.py`: a release-gate test that drives one fixture repository through `prepare`,
  `close-round` (non-final and final), `report-kit`, `report-author`, `report`, `launch-verify`, `observe`, `resume` and
  `launch-outcome` as real subprocesses, on twelve named paths plus a sibling-run close (`IMPL-11`).
- `tools/evidence_retention.py`: `list` shows each evidence run's size and status read-only; one classification keeps
  every run a cycle still needs and frees regenerable checkouts in closed, idle runs; `prune --apply` removes only what
  it frees, worktrees through Git, and writes a removal record; `close` marks a `cycle_complete` cycle's evidence and
  wave runs; both `~/.local/share/plumbrule/delivery-evidence` and `~/.local/share/plumbrule/waves` are covered
  (`IMPL-8`..`IMPL-10`, `IMPL-12`, `IMPL-13`).

### Changed
- A card whose every Source is closed by a committed `discharged` row leaves the dirty set; a `not checked` card that is
  cumulatively verified over an unchanged declared scope is admitted to a scoped outcome and its replay (`IMPL-1`,
  `IMPL-2`).
- A dispatch context binds the global-gate act its own attempt context names; one terminal-copy marker serves both
  ledger readers; sibling runs whose bases differ only by the round's own records close together; `close` hands
  `collect` only the selected subset's captures, and a partly admitted writer at its last admitted commit (`IMPL-3`..
  `IMPL-6`, v12 `CR-02`).
- `launch-outcome` derives each wave's captures from its close-round records on every route, `--ledger` included,
  skipping precommit snapshots and matching producing heads by content (`IMPL-7`, v15).
- The delegated close judges the newest corpus-sweep row and repeats the admitted-prefix cut; sequential writer
  delivery is proven by one coexisting-bytes reading (v12 `CR-01`, `CR-03`, v17).
- The Codex launcher and server versions are compared as whole SemVer strings, so a prerelease CLI (the ChatGPT.app
  bundle) is admitted and a release launcher beside a prerelease server is refused (v16).

### Fixed
- Prose that still refused a `not checked` card; padded card ids in the scoped replay and the outcome recovery; the
  re-recorder's refusal of a mandated-round-only change; a refused close-round rerun deleting a run's valid
  collection, and a rerun overtaken by later runs (v11, v13, v14).

### Known gaps (16.8.0)
- The phase contract admits no decision closure for an `EFF-nn`: an effect finding closed by a committed decision row
  stays in the effect queue, so `round_close.py resume` reports `cycle_complete: false`.

## [16.6.0] - 2026-10-23

Evidence: the [consumer routes and pipeline cuts](docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md) report with
[pragmatic review v4](docs/audits/pragmatic-review-report-v4.md) and [v5](docs/audits/pragmatic-review-report-v5.md) as
the cycle's roots, its [guide](docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md) and its two protected verifications
[0311](docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-0311.md) and [1528](docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md)
(31 of 32 cards verified; `IMPL-8` stays partial and OP-17 is discharged, decision G-66). Pipeline defects found while
delivering went through [v6](docs/audits/pragmatic-review-report-v6.md), [v7](docs/audits/pragmatic-review-report-v7.md),
[v8](docs/audits/pragmatic-review-report-v8.md) and [v9](docs/audits/pragmatic-review-report-v9.md) into this version and
closed as `landed` (G-65). Released without a closing outcome review by operator decision G-67: the effects stand on the
two verifications' effect readings.

### Added
- One `global-gate-resumption-v1` operator act continues a `GLOBAL_GATE` stop: `round_close.py observe/resume` and
  `round_evidence.py repair-preflight` take `--global-gate-resumption`, and the handover names that route
  (`IMPL-19`..`IMPL-24`).
- `close-round` keeps one record per run with its argv and run count; `launch-verify` derives its base, cards,
  verification, between-wave commits and target, and checks the judgment floor first; `report-kit` writes route files
  that `report-author` reads directly and refuses stale model evidence (`IMPL-8`, `IMPL-10`, `IMPL-11`, `IMPL-30`,
  v7 `CR-06`).
- A pipeline-only IV is declarable (`Reach: pipeline`) and proposed for the next release (`IMPL-17`).

### Changed
- `prepare` commits the wave's ledger reservation itself, so a wave closes without a hand commit or `--capture`
  (`IMPL-25`); the final close runs no integration lane, and a non-final close on the guide's last wave skips it
  (`IMPL-26`, v7 `CR-01`); one readings step serves the Claude and Codex final close (`IMPL-27`, `IMPL-28`).
- Delegated close: a measure-only no-delivery workstream is admitted, a `no-test-owed` row stands in for a
  documentation card's test row, cards are attributed from the commit subject's `[IMPL-n]` list, and only the prefix
  before a refused card's commit is admitted (`IMPL-14`..`IMPL-16`, v6 `CR-01`, `CR-02`, `CR-04`).
- `before-verifier` and `launch-verify` exempt skipped cards and failed cards with no surviving bytes; default capture
  owners carry their commit; `claude_models.py refresh` waits out the launch margin (v7 `CR-02`..`CR-04`).
- Writers test only their own cards and modules; the integration lane measures the importer closure once. Launcher
  waits are 250 s per call, inside the prompt-cache lifetime. The integrator re-runs the executor's pending checks
  (v8 `CR-01`..`CR-03`).
- A native writer's whole commit stack is integrated, and each pick is checked against that commit alone (v9 `CR-01`).

### Fixed
- `launch-outcome` collects a wave whose reservation was committed after its writer base; `retain` keeps a launcher
  resumed from two Workflow directories; honouring ignores a kept stage record's resume history (`IMPL-1`, `IMPL-2`,
  `IMPL-9`, G-62).

### Known gaps (16.7.0)
- `resume` keeps a card dirty after its sole finding is discharged, so the cycle cannot reach a closing outcome;
  `launch-outcome` needs a capture for every wave of a multi-run round. 16.7.0 opens with an end-to-end delivery-flow
  test as a release gate.

## [16.5.0] - 2026-10-21

Evidence: the 16.4.0 round's repair verifications
[1347](docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1347.md)
and [1931](docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-1931.md)
(all 29 cards verified; the cycle closed `BLOCKED` at its global gate by operator decision G-16); the
[self-closing delivery and consumer routes](docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md)
report, its guide and its [verification](docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-verify-report-20261021-0254.md)
(26 of 28 cards verified); and the [legacy card grammar](docs/audits/operator-findings-20261020-2232-legacy-card-grammar.md)
report, its guide and its [verification](docs/impl-guides/operator-findings-20261020-2232-legacy-card-grammar-impl-guide-20261020-2240-verify-report-20261021-0758.md)
(`IMPL-1` verified). Released by operator instruction while the self-closing cycle's repair attempt 2 is in progress
(decision G-26).

### Changed
- A delegated wave closes itself: an executor header with trailing text or a repeat is read, admission is per card,
  each started worker prints one `codex://threads/<id>` link, the integration lane selects the transitive importer
  closure and runs after every non-final wave, and a died wrapper's cards retry without a sidecar (`IMPL-1`..`IMPL-3`,
  `IMPL-5`, `IMPL-20`, `IMPL-22`).
- `close` drops the `install`, `prepare-next` and `re-test` steps with `--no-install`, `--next` and `--retest`;
  `integrate` and `wave_driver.py` drop `--after-close` and the base-equality refusal; the wave gate leaves the
  overlap rule to `collect`; honouring reads the executor session from the launcher record `retain` kept
  (`IMPL-7`, `IMPL-8`, `IMPL-15`..`IMPL-19`).
- `round_close.py report-kit` writes the drafter's and signer's briefs and launch scripts; the renderer always emits
  the header-only `## Card walk` table; supersession refusals name the canonical ending; a bespoke reading declares a
  positive control before emission (`IMPL-9`..`IMPL-11`, `IMPL-28`).
- `round_close.py resume` admits the resource and report-readiness global-gate resumption acts, and linked-attempt
  accounting counts a round resumed by an act once (`IMPL-12`).
- `launch-outcome` and `launch-verify` read Git through physical paths while keeping canonical identities (a
  `docs/plumbrule/` artifact root), `launch-outcome` refuses `--collection` with `--capture` and checks the model cache
  before its first step, and `--capture-base` is refused before any gate when it is not a full SHA
  (`IMPL-14`, `IMPL-23`..`IMPL-26`).
- `finding_guard.py` reads a guide's legacy card grammar (`### IMPL-01 — Title` with one `- Source:` bullet) with its
  exact source and refuses it where it is not exact (legacy grammar `IMPL-1`).

### Fixed
- A committed not-read recovery validates against the evidence it recorded, so `check` passes after its original
  rollout is pruned (`IMPL-4`).
- The 16.4.0 round's six partial cards were repaired and verified in two repair rounds: a committed legacy
  supersession section is read by one general rule and its successors from HEAD, an unrelated SPA-worded report
  leaves `correct-supplement` intact, and an integration-only `launch-verify` collection receives its repair cards
  (that round's `IMPL-13`, `IMPL-14`, `IMPL-20`, `IMPL-21`, `IMPL-28`, `IMPL-29`; operator decision G-12).
- The delegated wrapper reads the Codex event stream by newline only, so a raw U+2028 keeps the receipt (G-21); a
  finding outside a running cycle, committed mid-cycle, is carried through the next observation and reported, never
  refused (G-22).

### Known gaps
- Self-closing delivery `IMPL-13` (native `resume` on SPA's docs after `correct-supplement` and an O(3) observation):
  repaired in `ff17324c` and re-measured by the integrator, not yet independently verified. `IMPL-27` (one end-to-end
  close of a failed card with a dead launcher) remains partial; both are in the cycle's repair attempt 2.
- A Review Cycle stopped at `GLOBAL_GATE` on a real failed regression or quality gate has no supported continuation,
  and `resume` binds `O(0)` to the current open set instead of its own snapshot (reported by a consumer; next release).
- The 16.4.0 round's outcome review (`docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md`)
  emits `EFF-01`: since `fb9ceea0`, `retain` refuses a launcher resumed from a second Workflow directory
  (`WAVE_DRIVER_RETAIN`); next release.

## [16.4.0] - 2026-10-20

Evidence: the [delegation, readiness and cost](docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md)
report, its guide, the [implementation report](docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-impl-report-20261020-0117.md)
and the [verification](docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-verify-report-20261020-0310.md)
(23 of 29 cards verified; released without a repair round by operator decision G-09, the six partial cards carry to
the next round).

### Changed
- Collection and launch cost: `_writer_precedes` reads one memoized `diff-tree` per commit pair, one protected
  launch derives writer provenance and card coverage once, and `review_evidence.py build` measures its range once
  (`IMPL-1`, `IMPL-2`, `IMPL-9`).
- The wave gate admits the sequential same-agent re-delivery `collect` proves; the template's integration wave and a
  record-only files cell pass plan ownership (`IMPL-3`, `IMPL-4`).
- A delegated writer reports a pending-only card `OK`, an unreadable or failing relay starts the fix stage, and a base
  negative control is admitted; honouring reads the launcher that started the wrapper and `retain` keeps a resumed
  pipeline (`IMPL-10`, `IMPL-11`).
- The final close's integration lane runs in its own process; a later run of one wave integrates on top of the
  earlier close it names (`IMPL-12`, `IMPL-15`).
- Protected workspace readiness and the protected Codex launch measure capacity before any owner turn; a Codex turn's
  input is bounded before `thread/start` and a verifier's deadline starts at its turn; `launch-outcome --runtime codex`
  passes an explicit owner budget (`IMPL-8`, `IMPL-16`, `IMPL-26`, `IMPL-27`).
- Lifecycle readers: ledger identity is read from the reader-visible header only, a documented scoped outcome is not a
  hunt, a continuation proof reads its grants and ledger at its own first write, resume replays committed scoped
  outcomes, and one consumer-derived readiness check runs at every hook before a paid verifier, proving `not attempted`
  waves and an owed supplement (`IMPL-17`, `IMPL-18`, `IMPL-19`, `IMPL-22`, `IMPL-23`, `IMPL-24`).
- A direct-only target-IV replan ignores refs a queued effect batch owns; PHPUnit data-set predictions match; the
  entrypoint tests' skip reason is the sandbox probe's own refusal; research, mapping and drafting helpers resolve an
  advisory `standard` route (`IMPL-5`, `IMPL-6`, `IMPL-7`, `IMPL-25`).
- The delivery context ceiling was re-floored to 263,000 B before the round's growth (operator decision G-02).

### Known gaps (partial in the verification, next round)
- `IMPL-13` and `IMPL-14` (`launch-verify` reads the head every collection reaches; one required reading per shared
  command) and `IMPL-29` (the promoted Codex terminal pair) work as designed, but their source readings are defective
  (`IV-01`..`IV-03`).
- `IMPL-20` and `IMPL-21`: a repository-wide successor scan still refuses when any unrelated report uses the older
  supersession wording; `IMPL-28`: `references/full-measurements.md` does not yet document the v2 same-head descriptor.

## [16.3.2] - 2026-10-19

Evidence: the [Codex rollout compression and recovery](docs/audits/operator-findings-20261019-1404-codex-rollout-compression-recovery.md)
report, its guide, implementation reports
[1650](docs/impl-guides/operator-findings-20261019-1404-codex-rollout-compression-recovery-impl-guide-20261019-1424-impl-report-20261019-1650.md)
and [2005](docs/impl-guides/operator-findings-20261019-1404-codex-rollout-compression-recovery-impl-guide-20261019-1424-impl-report-20261019-2005.md),
and verifications
[1803](docs/impl-guides/operator-findings-20261019-1404-codex-rollout-compression-recovery-impl-guide-20261019-1424-verify-report-20261019-1803.md)
and [2118](docs/impl-guides/operator-findings-20261019-1404-codex-rollout-compression-recovery-impl-guide-20261019-1424-verify-report-20261019-2118.md)
(3 of 3 cards verified).

### Fixed
- Every native Codex rollout reader falls back to the `.jsonl.zst` sibling Codex leaves after compressing an old
  session, verifying digests over the decompressed bytes; without `compression.zstd` (Python before 3.14) it refuses
  with a named reason (`OP-01`).
- A historical, committed not-read recovery re-validates its launch route against the toolkit it was launched from,
  not the toolkit now running it (`OP-02`); the Handoff Scope error that followed both failures is gone (`OP-03`).
- Measured on a consumer: `finding_guard.py open` over a repository holding such a recovery exits 0 again (1 on 16.3.1).

## [16.3.1] - 2026-10-19

Evidence: the [SPA consumer cycle's delivery gaps](docs/audits/operator-findings-20261016-0502-spa-consumer-delivery-gaps.md)
report, its guide, [implementation report](docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-impl-report-20261019-0013.md)
and [verification](docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md)
(16 of 16 cards verified).

### Added
- The managed probe runner admits PHPUnit (`phpunit` inside the checkout, or `php` — any interpreter path whose runner
  name is `php` — with `-d key=value` options before it), counts both PHPUnit summary forms, reads numbered failures as
  `Namespace\Class::method` identities that keep their ` with data set …` suffix, and refuses a summary that contradicts
  the exit status (`OP-03`).
- A probe may declare `scenario_identity` and `scenario_count` for one project command (`bash <script>`, `php <script>`
  with its arguments, or an executable inside the checkout); its result is the script's own exit status with per-step
  argv, exit status and bounded stdout/stderr, never a test count, and adjacent declared scenarios that share a command
  and a target each measure their own baseline (`OP-05`).
- A declared overlay may be a dependency directory (for example a Git-ignored `lib/vendor`): it is snapshotted with its
  bytes, modes and contained symlinks, counted in full before allocation and copied, never linked, into the scratch
  checkout; the protected bridge's `run-probes` takes it as `dependency_overlays` (`OP-06`, SPA GATE-12 item D).
- A PHPUnit `Probe results` row, or a canonical managed `run-probes` row, may name PHPUnit or declared-scenario
  identities in `Reddened` (`OP-04`); a staged guide whose guide-time reading is cut by its own backticks is refused
  (`OP-12`).
- A native Codex workstream takes its calibrated retry, and a retry may name a strict subset of its predecessor's cards
  — the failed or unreported ones of a readable report, a native child's unframed final message included (`OP-07`,
  `OP-08`); native bind writes the card metadata a retry reads (`OP-09`).
- `close-round` captures operator commits between waves as an act collection and hands the cumulative collection on
  (`OP-10`); a card re-delivered by a later writer is admitted when the earlier writer's commits landed verbatim, commit
  by commit, before the later writer's base (`OP-15`).

### Changed
- The Codex judgment floor is `high/default`: synthesis, verification, closing outcome and the report signer run on
  Sol 6.1 at its strongest effort, Astra only as the promoted rung (`OP-01`, operator decision D11-A).
- `close` and `close-round` forward `--shared-serial` and `--authoritative-attribution` to the shared-mode gate (`OP-02`).
- `review_evidence.py` reads Git once per measurement instead of once per tracked file (`OP-11`), and its comment
  detector ignores comment markers inside string literals (`OP-13`).
- The integration lane keeps both sides of a rename (`OP-16`); the owned-files rule sentence of the integrator and fix
  briefs is pinned exactly (`OP-14`).

### Migration
- A consumer report whose review evidence was measured before 16.3.1 and is staged after it must re-run
  `review_evidence.py build`: the comment detector's counts changed.
- A Codex-orchestrated cycle's judgment owners now resolve to Sol 6.1 (`high/default`); Astra needs the promoted rung.
- PHP probes: write a direct PHPUnit `Command` as the runner argv, and predict PHPUnit identities in the form the runner
  prints (`Namespace\Class::method`, with the data set as printed).
- Pass a Git-ignored dependency directory as `--overlay <dir>` (managed route) or `dependency_overlays` (protected
  bridge); the base must track no path under it.

## [16.3.0] - 2026-10-15

Evidence: the [delivery speed and quality](docs/audits/operator-findings-20261015-0015-delivery-speed-and-quality.md)
report (items marked *speed*) and the
[delivery close and Codex parity](docs/audits/operator-findings-20261015-1428-delivery-close-and-codex-parity.md) report
(items marked *parity*).

### Added
- `wave_driver.py launch-outcome` assembles a closing outcome owner's protected launch: with `--ledger` the latest
  `O(n)` observation must be committed, continuous and empty of target refs before any other step, then capture,
  collect, merge, launch preconditions, admitted state, preflight, a launch context carrying the `/outcome-review`
  instruction, task class `outcome measurement`, `invocation_mode: closing` and the strongest judged tier, payload and
  dispatch calls; `report_preflight` binds `Protected admission` under an outcome report's `## Review moment` (*speed*
  `OP-05`). It collects once per wave of the verified cards, in wave order, and writes the envelope `authority`
  `final` (*parity* `OP-12`); with `--runtime codex --codex-catalogue <file>` it writes a protected app-server dispatch
  through `codex_thread.py --task-class verification` that passes the real protected preflight (*parity* `OP-07`).
- `close-round --final` takes `--gate-command <argv>`, `--no-context-budget` and `--no-install`: a consumer repository's
  final close runs its own gate through `gate-run` as step `target-gate`, records context and install as skipped with
  their reasons, and the handover prints the gate record, its environment file and each reading's output (*speed*
  `OP-04`).
- `close-round --final` runs an `integration-lane` step between `clone` and `full-gate`:
  `concurrent_test_run.integration_modules` selects the cumulative `wave` set, every test module whose AST imports a
  changed Python file (a deleted module's importers included; a non-Python path, a symlink included, adds none) and the
  four global readers, runs them in the final clone under the host gate lock, and a lane
  failure stops the close before the full gate (*parity* `OP-04`).
- Codex CLI parity: `codex_wave.py close --integration --final --gate-command <argv>` runs a clean clone, the target gate
  through `gate-run` and the readings of every wave through the closing one (a card subset runs exactly its cards'
  readings) (*parity* `OP-06`), and a per-run close journal reuses a validated or journaled capture for a reclaimed
  worktree and resumes a partial cherry-pick only on an exact recorded prefix (*parity* `OP-05`).
- `collect` lets the integration owner adopt a path a named writer produced outside its agent line when it declares
  that path with `--integration-path` and a reason; the collection records each adoption under `integration_adoption`
  with the writer, agent, path and reason, an undeclared path still refuses, and an owner label grants nothing
  (operator decision D9-A).
- `workflow_codex.py wait --rounds N` repeats the bounded wait inside one call, and the launcher brief waits
  `--seconds 50 --rounds 10` in one Bash call (*parity* `OP-10`).

### Changed
- `launch-verify` writes `reasoning_tier` and `required_reasoning_tier`, the strongest judged tier of the report's
  attempted cards and never below `standard/promoted`, into both the preflight and the launch envelope (*speed*
  `OP-06`).
- `launch-verify` and `launch-outcome` build their inventory, launch context and dispatch call through one
  `build_protected_launch_bundle`, share the Workflow `agent()` launch-call entry, and bind and write the dispatch call
  through one step (*parity* `OP-01`).
- The delegated pipeline reads each card's `OK` or `FAILED` status and the terminal state from the executor's own
  output, in the forms executors write (a list marker, bold markers, a colon or a dash, a one-line summary, a single
  workstream header's terminal state): an executor-declared failed card or `blocked` state starts the fix stage
  whatever the integrator returns, and close refuses an executor-failed card without a `Fixed-by` commit (*speed*
  `OP-08`). One `Fixed-by` commit credits every executor-failed card whose integration rows name it (*parity*
  `OP-08`).
- Integrator and fix briefs require `cd <worktree> && ` before every shell command, `--root <worktree>` on any commit
  route and a toplevel check before each commit (*speed* `OP-10`), list the agent's owned files and say that a change
  outside them is reported (*parity* `OP-09`).
- `close-round` reports `partial` while a delegated workstream stays refused, lists each refused workstream with its
  cards and reason in the handover, and marks a rerun that replaces a complete admission (*parity* `OP-02`, the speed
  round's verification `IV-02`).
- The protected Codex verifier admission derives the attempted cards' judged tier and refuses a missing
  (`PROTECTED_REASONING_TIER_REQUIRED`) or mismatched (`PROTECTED_REASONING_TIER_MISMATCH`) tier before any thread
  exists (*parity* `OP-11`).

### Fixed
- `close-round`'s readings step reads both reading forms the card template admits, longer code spans and proxy tails,
  and records a manual observation without running it (*speed* `OP-01`); it runs command readings through
  `/bin/sh -c` from the final clone root (*parity* `OP-03`, the speed round's verification `IV-01`).
- `prepare --decisions` keys are read in card identity (`IMPL-09` is `IMPL-9`), and two keys naming one card refuse
  (*speed* `OP-02`).
- A refused collection leaves no `collect.json` or step artifact behind; artifacts publish atomically after success
  (*speed* `OP-03`).
- `round_close.py resume` at a clean verification names the owed closing outcome and its `launch-outcome` route
  (*speed* `OP-07`).
- Integration-table rows read a backslash-escaped pipe as a literal pipe and refuse a wrong cell count by name instead
  of dropping the row (*speed* `OP-09`).
- Outcome review's Step 6 matches padded and unpadded card IDs (*speed* `OP-11`), and the staged proxy reader reads a
  consumer's source report from the bound target (*speed* `OP-12`).
- Two tests pin the final handover's printed `--integration-base` (16.2.0's `IV-01`).

### Migration
- Close a delegated run prepared before 16.3.0 with the toolkit that prepared it: its integrator and fix briefs differ
  (`DELEGATED_RESUME_ROUTE` on `resume`), and 16.3.0's close admission requires every declared card's status in the
  executor's output.

## [16.2.0] - 2026-10-14

Evidence for every item: the [consumer delivery gaps](docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md) report.

### Added
- `wave_driver.py close` and `close-round` take a repeatable `--with-run RUN_ID`, so a mixed wave (a native run plus a
  delegated run at the same guide, wave and base) closes in one pass: collect gets the union of the runs' cards and
  tier honouring runs once per run with that run's own resolution, records and cards (`OP-06`).
- Every new `IV-nn` finding ends its Problem cell with `Reach: {class}; trigger: {input}; evidence: {source}`, the class
  one of `production`, `reachable`, `synthetic` or `none`. A staged reader in `tests/test_falsifiable_card_contract.py`
  refuses a new verification report whose IV lacks it, and `impl-guide`'s triage proposes `rejected` by default, with
  the declared trigger as `Revisit when`, for a `synthetic` or `none` IV that no active card plans (`OP-17`, operator
  decision D1-B).

### Fixed
- A delegated workstream's commits reach integration: `close` integrates every commit its delegated admission records,
  oldest first, instead of only the declared `--writer` heads, so a multi-commit workstream no longer lands partially
  with no error (`OP-01`). `close-round` captures each delegated worktree with `--runtime codex` (`OP-02`).
- A non-final `close-round` supplies its own skips for `context`, `install`, `commit` and, without `--next`,
  `prepare-next` (`OP-03`).
- A close reruns after reclaim and after HEAD moved: retain accepts identical bytes, a reclaimed writer reuses its
  retained capture and its recorded delegated receipt, and an existing integration capture is set aside and
  re-captured from its recorded base (`OP-04`, `OP-05`).
- The final `close-round` handover prints the run's declared base as `--integration-base`, and `launch-verify` refuses
  a base other than the head the last `--collection` reaches (`OP-07`); it binds every guide source through the
  progress reader, quoted or not (`OP-08`).
- `prepare`'s free-disk check counts the primary checkout's ignored files per worktree when an install command is
  declared (`OP-09`).
- The integration boundary admits `docs/plumbrule/audits/`, `docs/plumbrule/cycle-state/` and
  `docs/plumbrule/impl-guides/`, never `docs/plumbrule/` itself (`OP-10`).
- A native writer's capture reads its transcript's final reply, so a completed writer whose transcript the harness ends
  with a `prompt_snapshot` row captures as complete (`OP-11`, 16.1.2's `IV-01`).
- The terminal owner's references state its grant, the bootstrap commands plus its launch-bound `read-source` reads,
  and `read-source` refuses a repeated binding option (`OP-12`, `OP-13`).
- `report-route` records its model evidence's stale time and seconds left and refuses `CLAUDE_CATALOGUE_EXPIRING`
  under a 600 s launch margin (`OP-14`); a signer's card keys are compared in card identity, so `docs/plumbrule` paths
  sign (`OP-15`); the delegated integrator brief names the `test` row of a card with no test of its own (`OP-16`).

### Migration
- A delegated run prepared before this release cannot `resume` after it (its integrator brief changed:
  `DELEGATED_RESUME_ROUTE`); prepare a successor run. Closing such a run is unaffected.
- A verification report committed after installing this release needs the `Reach:` clause on every new IV row, or the
  staged gate refuses it; a verifier that ran under 16.1.x and emitted IVs must add the clause before its report is
  committed.

### Known
- The final `close-round` handover's printed `--integration-base` (the run's declared base) is pinned by `OP-07`'s
  reading but by no unit test: the two tests `IMPL-5` planned were not written (`IV-01` of this round's verification,
  `Reach: none`). Its triage proposes `rejected` by default under this release's IV rule.

## [16.1.2] - 2026-10-14

Evidence for every item: the [transcript retain](docs/audits/operator-findings-20261014-1405-transcript-retain.md) report.

### Fixed
- `wave_driver.py retain`, and `close-round`'s retain step, keep a completed Workflow transcript that the harness ends
  with an `attachment` row such as `prompt_snapshot`. One rule, `_workflow_final_reply`, skips trailing rows that are
  neither assistant nor user messages; the completeness check, retain's launcher header and
  `delegated_routing.stage_due` all read the final reply through it instead of the last row, so a delegated run whose
  transcripts end that way closes again (`OP-01`).

### Known
- `protected_runtime_record.py` still reads a native Claude writer's terminal state from its transcript's last row,
  so a writer transcript the harness ends with a `prompt_snapshot` row would capture as blocked (`IV-01` of this
  round's verification; not yet observed on a writer). The next release repairs it.

## [16.1.1] - 2026-10-14

Evidence for every item: the [session effort guard](docs/audits/operator-findings-20261014-1112-session-effort-guard.md) report.

### Fixed
- `wave_driver.py prepare` reads only `CLAUDE_CODE_EFFORT_LEVEL` as a session effort override. `CLAUDE_EFFORT`, the
  session's own effort that Claude Code exports, replaces no requested effort (four headless probes), so a session
  running below `max` is no longer refused a high-tier writer at Opus 5.5 `max` and pushed onto Fable 5.1; the conflict
  refusal between the two variables is gone, and the `claude` children the toolkit starts still drop both (`OP-01`).

## [16.1.0] - 2026-10-14

Evidence for every item: the [standard writer and report signer effort](docs/audits/operator-findings-20261014-0752-standard-writer-and-signer-effort.md) report.

### Changed
- Standard-tier writers default to Sonnet 5.5 at `high` instead of `xhigh`: the `standard` row's default rung in
  `references/runtime-execution.md` now reads `high`, so every standard writer, the delegated pipeline's integrator and
  fix stages, the delegated coordination child and a single-author report's signer launch at that pair, while a failed
  card still retries on Opus 5.5 at `xhigh`. Measured on one card before the change: cost 0.59x and wall time 0.42x of
  `xhigh`, with the same readings and tests met (`OP-01`).
- A multi-card report's signer runs at Opus 5.5 at `high` instead of `xhigh`: the `standard` row's promoted rung carries
  a `report signer effort` that only report signing reads (`tools/implementation_authorship.py`), so planning, semantic
  review, synthesis, the gate owner, the standard retry and the protected judgment floor stay at Opus 5.5 `xhigh` or
  stronger; a contract without the note, and every report committed before it, keep the rung's own effort (`OP-02`).

## [16.0.0] - 2026-10-14

Evidence for every item: the [outcome-recovery eligibility](docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md), [probe external storage](docs/audits/operator-findings-20261006-1112-probe-external-temporary-storage.md), [EFF replan dispatch budget](docs/audits/operator-findings-20261006-1817-eff-replan-dispatch-budget.md), [EFF report Source reports](docs/audits/operator-findings-20261007-1035-eff-report-source-reports.md), [EFF branch terminal stop](docs/audits/operator-findings-20261008-1208-eff-branch-terminal-stop.md), [routing/binding repair](docs/audits/operator-findings-20261008-2231-routing-binding-repair.md), [toolkit defect repair](docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md) (cards `IMPL-1`-`IMPL-18` of its [guide](docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md)), [closing-outcome owner replay](docs/audits/operator-findings-20261012-1130-closing-outcome-owner-replay.md), [terminal on-demand reads](docs/audits/operator-findings-20261012-1701-terminal-owner-on-demand-reads.md) [delivery overhead cuts](docs/audits/operator-findings-20261013-0618-delivery-overhead-cuts.md) [verifier gate-reuse effect](docs/audits/operator-findings-20261013-1616-verifier-gate-reuse-effect.md) and [gate-identity polish](docs/audits/operator-findings-20261013-2143-gate-identity-and-launch-polish.md) reports.

### Added
- `references/scratch_workspace.py run-probes` accepts an opt-in `--capability external-temporary-storage`, so a
  managed probe whose test builds Git fixtures under the temporary root gets a scored verdict instead of an
  automatic `temp-root-contained` refusal (`OP-01`, `OP-02` of the probe external-storage repair).
- `wave_driver.py close-round` closes a wave — retain, writer captures and commits, the `close` steps and, with
  `--final`, the official gates in a clean shared clone and the cards' readings — and writes a compact handover for the
  next round's fresh orchestrator session; `wave_driver.py launch-verify` assembles the whole protected verifier launch
  (integration-final capture through the dispatch call), carrying declared integration repairs, each collection's
  own flag, the launch's host facts and the gate run's environment values; the final close's handover names it with
  every input that close's collect received. Together they replace about twenty hand-run orchestrator commands a round
  used to need (`OP-04` of the delivery overhead cuts).
- A lost writer can be captured as a declared loss with its card parked on a decision, an unlaunched reservation
  can be relaunched at no extra cost, the terminal gains a `committed-operator-decision-v1` gate that stops
  `BLOCKED`/`MATERIAL_DECISION` (never `SUCCESS`) for a card a committed decision explicitly moved, and
  `claude_models.py refresh`/`record-probes` capture fresh per-host Claude evidence from native transcripts
  (`OP-24`, `OP-25`, `OP-27`, `OP-34`, `OP-36`).

### Changed
- **BREAKING — the delegated Codex pipeline drops its reviewer stage.** A delegated card now renders only
  launcher, integrator and fix: the integrator applies the executor's bytes and re-runs the card's own tests and
  reading itself, and the fix pass runs only on that re-measurement's `REMEASUREMENT=FAIL`; `impl-verify` remains
  the one independent review. The launcher renders on `claude-haiku-5-5` `low`, integrator and fix at the card's
  own tier, every effort explicit (`OP-08` of the delivery overhead cuts).
- A Review Cycle now ends at a clean verification chain plus achieved closing outcomes: `resume_machine`
  reconciles only the cycle's own refs — an open finding outside the cycle is reported, never a blocker — and
  owes no terminal; the protected terminal becomes an optional, operator-requested attestation (`OP-01` of the
  delivery overhead cuts).
- Delegated card routing is bound against a plain session-model pin or artifact prose: model and effort derive
  only from the card's tier, the Start profile and the routing table, and an override needs a recorded operator
  decision naming exact cards, roles, model and effort; an execution runtime/delegation-scope choice now binds
  only the one Review Cycle invocation that recorded it (`OP-01`-`OP-03` of the routing/binding repair).
- Codex calibration moves to the live-catalogue-resolved `gpt-6.1-sol`, with a sanctioned Luna `max` → Sol 6.1
  retry rung; every Claude launch the toolkit makes, terminal owner included, now resolves to the newest
  evidenced release of its family through `tools/claude_models.py` rather than an alias or a stale table entry
  (`OP-04`, `OP-06` of the routing/binding repair).
- Implementation reports split authorship: an evidence-only drafter (`claude-sonnet-5-5`, calibrated effort)
  assembles the draft from durable round records, and a `standard/promoted` signer (`claude-opus-5-5` `xhigh`)
  decides outcomes and deviations and signs; a draft-only or below-floor-signed report is refused. A one- or
  two-card report whose outcomes are all `implemented` has one standard-tier author who signs it with no separate
  drafter (`report-route --report`), behind the same staged readers (`OP-09`, `OP-10` of the routing/binding repair;
  `OP-05` of the delivery overhead cuts).
- Every lifecycle role's staged gate now also runs the lightweight reader, guide and outcome commits the
  falsifiability and report readers, and implementation and verification commits the goal reader and the wave-gate
  field sweep; the guide sweeps read guides only, and the outcome-recovery reference no longer owes a terminal after
  a drained effect queue (`IV-01`, `IV-03` of the overhead cuts' first verification; `OP-01` of the gate-reuse report).
- A writer walks and mutation-measures a card only when its DoD names a probe, otherwise running targeted tests
  and its own reading; a protected verifier reuses the orchestrator's `full-gate-run-v1` records across a receipted
  report commit by default instead of running the whole tree again — a receipt counts only for a role a v2
  `.plumbrule/full-gate-boundary.json` lists in `receipt_roles` (this repository lists implementation and verification,
  after `ReceiptRoleCensusTests` pinned every whole-tree reader of report paths inside those roles' staged gates), and
  `gate-run` writes the run's environment values beside its log, which `launch-verify --gate-environment` hands over
  and `gate-reuse --environment` re-probes under, so a verifier with another `PATH` still reads the run; a closing outcome reuses a verification's
  reading of an effect whose covering scope is unchanged; and a wave whose writers committed nothing ends
  `wave N: blocked — no writer commit` before integration (`OP-02`, `OP-03`, `OP-06`, `OP-07` of the delivery
  overhead cuts; `OP-02`, `OP-03` of the gate-reuse report).

### Fixed
- A verification's reuse claim names the environment file it was admitted under (path and SHA-256), and draft
  preflight re-checks it under those values instead of the reader's own environment; the
  claim's commit is read from the claim, never from a digit run in the recorded command. A full-gate run record also
  binds `git`, `node` and `shellcheck` when they resolve and every argv file outside the repository, so a changed
  tool or gate script refuses reuse (`OP-02` of the gate-reuse report and `IV-01`, `IV-02` of its verification;
  `OP-01`, `OP-04` of the gate-identity polish).
- `close-round`'s final readings follow the round's declared card subset, and `launch-verify` refuses
  `--measurement-repairs` or `--attempt-context` without `--verification` before its first step (`OP-02`, `OP-03`,
  `OP-05` of the gate-identity polish).
- Outcome recovery's `prepare` no longer refuses a consumer whose accepted Goal selects a subset of a historical
  source: eligibility, measurement and exclusion rows derive from the Goal/guide/closing chain's selected subset
  instead of demanding coverage of every source finding (`OP-01`, `OP-02` of the outcome-recovery eligibility
  repair).
- An EFF replan guide's first dispatch is now admitted and budgeted from its own closing-outcome source, its
  reports may declare that source as `Source reports`, and the protected terminal owner can reach the stall or
  bound stop a replay derives after consuming an EFF branch's closing outcomes (`OP-01`/`OP-02` of the
  dispatch-budget, Source-reports and branch-terminal-stop reports).
- `round_close.py resume --outcome` and the protected terminal owner now replay a closing outcome whose owner
  identities are fresh distinct labels — the convention Claude Workflow outcome launches use — instead of
  requiring all three equal, and the terminal dispatches its bound originals on demand
  (`protected-dispatch-request-v2`) so a long cycle's terminal fits one native session (`OP-01`, `OP-02` of the
  owner-replay repair; `OP-01` of the on-demand-reads repair).
- The delegated Claude→Codex pipeline no longer loses a finished executor run to an unretried rollout bind or an
  early launcher return it cannot reattach, and records the launcher's installed CLI so an npm `codex.js` is
  admitted. It also stops starting later stages after an executor delivered nothing, attributes a Claude fix-stage
  commit to that stage rather than the executor, closes each delegated workstream on its own instead of aborting
  the whole wave, launches stages without harness isolation they could not use, and reads a zero-padded card id
  the same as the plan's own spelling (`OP-01`-`OP-08`, `OP-11`, `OP-37` of the toolkit defect repair).
- Writer briefs gain a declared install command and a fence against the operator's session memory; native Claude
  writer worktrees are provisioned at the exact expected base, and a native writer's transcript is retained to
  its declared record path by the generated brief's digest (`OP-09`, `OP-10`, `OP-12`, `OP-13` of the toolkit
  defect repair).
- Wave close re-tests the writers' integrated HEAD instead of the pre-integration wave base, takes its
  integration capture and collects in one pass instead of three hand-run steps, derives tier-honouring's inputs
  and each capture's owner from the run itself, and reclaims the wave's own worktrees wherever the run put them
  (`OP-14`-`OP-22`).
- Readiness derives its required cards from the report's own Card-results rows; lifecycle readers read only
  Markdown as Markdown and name a missing target-repository index entry instead of a bare `KeyError`;
  `CLAUDE_CODE_EFFORT_LEVEL`/`CLAUDE_EFFORT` overrides are dropped from every Claude child the toolkit starts; and
  a committed signed implementation report now records the signing contract identity (toolkit commit plus the
  judged `runtime-execution.md` digest) it was judged under, so a later calibration edit cannot turn it red
  (`OP-23`, `OP-26`, `OP-28`-`OP-33`, `OP-35`, `OP-38`).

## [15.5.0] - 2026-10-05

Evidence for every item: the projection [`merged-review-v8`](docs/audits/merged-review-v8.md), its
[implementation guide](docs/impl-guides/merged-review-v8-impl-guide-20261005-1045.md), and the
sources it plans — [`operator-findings-20261005-0917-delivery-followups`](docs/audits/operator-findings-20261005-0917-delivery-followups.md),
[`tests-review-report-v2`](docs/audits/tests-review-report-v2.md) and `IV-01` of
[`latest-changes-review-20261004-0902-verify-report-20261004-1951`](docs/impl-guides/latest-changes-review-20261004-0902-verify-report-20261004-1951.md).

### Added
- A model release needs no toolkit edit. A listed Claude identifier is its family's minimum, read by
  one ID reader and one at-or-above predicate in tier honouring, the operator-pair and cardless-rung
  validators and the protected judgment floor. The documented protected inventory passes the
  family alias, and `rung` hands it for cardless `final` routes, so the newest model runs
  (`OP-01`, `OP-02`, `OP-03`). Codex resolves the newest
  `gpt-<version>-<line>` release the live catalogue offers at or above the calibrated one, on the
  CLI listing and the native catalogue alike (`OP-06`). The judgment floor is not lowered.
- `wave_driver.py prepare --decisions <json>` and `codex_wave.py --decisions` render operator gate
  answers and approved criteria into the writer brief through one code-owned section bound by
  digest, refusing a card outside the wave or the selection (`OP-04`).

### Changed
- `tools/concurrent_test_run.py` runs one job per physical core by default (half the logical count
  when the physical count is unreadable); `--jobs` still overrides and the 1,800 s module bound is
  unchanged. `tests.test_terminal_owner`, `tests.test_round_close`,
  `tests.test_round_close_outcome_recovery` and `tests.test_asystent_round18_flow` are split by
  measured cause into `_2` shards, keeping every test and assertion (`CR-02`).
- The documented protected-admission producer invocations name `--launch-context` (`OP-05`).

### Fixed
- The report-reader sweeps of `tests.test_report_content_contract_2` derive the pre-admission legacy
  set once and validate each verification report once per corpus state, keyed on root, HEAD, the
  index, the staged subject and the corpus (`CR-01`).
- `tests.test_asystent_historical_op16` launches its fresh verification at the floor-resolved Codex
  pair and commits its copied ledger before `observe`, so the module passes again (`IV-01`).

## [15.4.1] - 2026-10-04

Evidence for every item: the review
[`latest-changes-review-20261004-0902`](docs/audits/latest-changes-review-20261004-0902.md) and
its [implementation guide](docs/impl-guides/latest-changes-review-20261004-0902-impl-guide-20261004-0953.md).

### Fixed
- A promoted package on a high judged Claude card no longer refuses every pair: the judgment floor
  resolves only to a rung the runtime's advisory column defines, so Claude `high` with a promoted
  profile takes its one `high` rung (Opus 5.5 `max`, Fable `xhigh`/`high`) (`LCR-01`). Every tier
  field an envelope names raises the floor, in preflight and in `protected_pair` (`LCR-09`).
- `protected_runtime_record.py --preflight` returns the canonical `pre-admission-blocked-v1`
  handoff, with a `reason`, for a judgment refusal of a well-formed inventory instead of a traceback
  or exit 1: a pair below the floor, a call or context naming no `runtime`, a Codex call naming no
  `catalogue`, an unreadable catalogue (`LCR-02`). Malformed JSON or structure still exits 1.
- One judgment ladder, `judgment_pairs_at_or_above` in `tools/launch_preconditions.py`, serves
  preflight, the Codex launch and the terminal owner, which still reads a retained owner at the
  floor it launched under. A call naming its pair through `model_selector` is read like its
  `parameters` (`LCR-16`); a corrupt catalogue or advisory table propagates under its own name
  instead of reading as a low owner, and a refusal names the pair and the allowed set (`LCR-23`);
  `rung`'s variant refusal advertises the floor-resolved routes (`LCR-24`); the runtime contract is
  read as UTF-8 at both remaining sites (`LCR-08`).
- The `coordination` row binds a delegated coordination child, not the operator-selected main
  session; the orchestrator runs the delegated whole-tree gate and the gate owner resolved under
  `## Independent judgment routing` interprets it; `judgment-routing.md` documents the complete
  `rung` command; a seeded-defect miss at a runtime's top rung stops at an operator gate carrying
  the miss (`LCR-18`, `LCR-19`, `LCR-21`, `LCR-11`).
- Tests now kill the six admission mutations, the terminal collect floor, the documented-inventory
  rewrite and the Claude cardless floor, and a reader pins the judgment-routing obligations and the
  three skills' citations of them (`LCR-07`, `LCR-12`, `LCR-13`, `LCR-14`, `LCR-15`).
- The operator gate for competing card interpretations, launch criteria a launcher can verify and
  the trimmed delegation facts are restored; every skill declaration names the judgment floor; the
  judgment handoff sits on the measured path; change-entry source authoring routes to a judgment
  owner; the commit hook and `--commit-index` refuse a staged version bump whose copies disagree
  (`LCR-04`, `LCR-05`, `LCR-06`, `LCR-10`, `LCR-17`, `LCR-20`, `LCR-25`).
- `python3 tools/context_packet.py protected-payload` no longer dies with `No module named 'tools'`
  on an `/impl-verify` instruction: run as a script, it puts the repository root on `sys.path` like
  its sibling CLIs, and a subprocess test pins it (`OP-01`, `OP-02` of
  [`operator-findings-20261004-2047-protected-payload-script-path`](docs/audits/operator-findings-20261004-2047-protected-payload-script-path.md)).

### What the judgment floor enforces
- Enforced in code, for new launches (`LCR-03`): `--preflight` blocks a pair below the floor;
  `produce_record` refuses every new admission, from the producer CLI and the Codex admission
  broker alike and for both runtimes, below the floor `_admit_judgment_pair` derives from the
  launch context it is handed (the envelope's judged tiers and Start profile, never below the
  runtime's own); a Codex pair is judged against the launch's live catalogue; `protected_pair`
  refuses a Codex owner below `high/promoted` before its thread exists; the terminal owner reads a
  retained owner at the floor its package profile implied when it launched.
- A Codex producer CLI run now needs `--launch-context` or `--dispatch-calls` to name the live
  catalogue, and `--launch-context` is what supplies the envelope's judged tier: without it the CLI
  applies the runtime floor only.
- Not enforced: planning, synthesis, gate and inline main-session ownership remain an instruction no
  executable checks, and a native identifier that is not a `claude-*` model is not judged on Claude.
  A bare in-process `produce_record` call is the reproduction of a retained admission and adds no
  envelope or Codex check; a reader pins which production call sites pass `judgment_context=`.
  Historical receipts validate exactly as before.

## [15.4.0] - 2026-10-03

### Changed
- Separate cheaper cycle coordination from planning, review, synthesis and final judgments.
  Judgment owners receive original requirements and evidence; each new protected launch resolves
  its own model and effort at the runtime's independent floor, regardless of the coordinator.
- Preserve implementation tiering and historical evidence. New Codex judgment launches use the
  Astra rung; Claude judgment launches retain the promoted Opus floor. Native and CLI dispatch
  reject missing or weaker judgment coordinates before launching.
- Breaking for a 15.3.0 caller: `protected_runtime_record.py --preflight` inventories must now name
  the selected call's `runtime` (or an `execution_context.execution_runtime`), and a Codex call or
  context names the live `catalogue`; an inventory in the earlier shape is refused.
- Breaking for a 15.3.0 caller: for a `final` route with `--selectors model,effort`,
  `launch_preconditions.py rung` now emits the canonical `claude-opus-5-5` in its `arguments`
  where it emitted the `opus` alias, and preflight requires that exact identifier.

## [15.3.0] - 2026-09-25

Evidence for every item: the
[repair record](docs/diagnostics/20260925-1920-stall-terminal-progress-links-cost-receipt.md).

### Added

- `tools/round_close.py cost-receipt --draft <draft> --artifact-path <path> --cost <cost.json>`
  embeds the code-owned `runtime-cost-receipt-v1` into an authored draft before its one
  `## Handoff`, through the existing producer and digest binding. It refuses a second raw Handoff
  (the projection reads the first) and CR line endings (its fence reader is LF-only).
- `tools/round_close.py preflight --require-cost-receipt` refuses a draft that carries no receipt,
  checks the receipt's commit is HEAD or an ancestor, and validates the bytes that will be committed.
- `extended-code-review` embeds and validates that receipt before saving whenever its reply is the
  eight-field compact projection, and its template gains a `**Cost vector:**` naming every attempt.
  An unmeasured attempt or local value means no receipt, the gap named, and the full report.

### Changed

- `round_close.py resume` reports `stop_reason`; a stop the replay returns sets `next_attempt: null`
  and the handover's own `next_action`. `round_evidence.py repair-preflight` names that stop
  (`STALL`) instead of `BOUND` or a raw transition error.
- `round_close.py progress` joins reports by their explicit link (`**Source:**`, Handoff `- Source:`,
  `**Source guide:**`, `**Impl guide:**`), knows a guide by its `### IMPL-nn:` card heading and a
  report by its card table, follows exact target-IV replans both ways, and counts an earlier guide
  only up to its replan source. A fork, cycle, unresolved replan source, foreign Goal package or
  unlinked namesake makes the chain head, the round rows and the budget fields
  `unavailable — {reason}` instead of the newest file.
- One Claude CLI start bound, `terminal_owner.CLAUDE_START_BOUND_SECONDS` (60 s), serves the native
  smoke and the production `--version` check.

### Fixed

- A cycle that stopped on a replayed STALL can reach the protected terminal attestation: `resume`
  no longer raises `resume: state: BLOCKED / stop_reason: stall`, and `terminal_owner` attests the
  stop under its real reason even with the budget spent, refusing closing outcomes and any history
  after the stop.
- `progress` on a target-IV replan no longer shows the previous guide's head and its own rounds as
  `running` when its verification reports are named `…-iv-verify-report-…`.
- The compact projection names a malformed receipt fence instead of calling it missing, resolves
  bare and grouped (`path#{A,B}`) Handoff Scope IDs, and reads severity from a severity cell
  (`❌ crit.`, `⚠️ med.`) before prose — an extended-code-review report projected 0 targets and
  `low` for its criticals.
- The native CLI smoke no longer times out on macOS's first-launch scan of a freshly written
  `claude` binary (measured up to 11.92 s against the former 10 s bound).

## [15.2.0] - 2026-09-25

### Added

- `tools/round_close.py resume` rebuilds an active cycle from its committed package, reports and
  ledger — verified and dirty cards, open IVs, spent rounds — and follows direct-only target-IV
  replans back to their chain root so cost continues; other replan shapes refuse.
- `tools/round_close.py terminal --context <context.json>` runs the independent terminal owner on
  Codex or sandboxed native Claude Code, commits one ledger through the staged role gate, mints the
  frozen v1 attestation and emits the Goal handoff. `--collect` resumes without relaunching;
  self-issued or substituted results refuse, and BOUND stays blocked with `product_success: false`.
- `tools/round_evidence.py measurement-repair` admits a same-guide supplement for an independently
  adjudicated reader correction, including a reader a verified card owns, and `repair-preflight`
  refuses a missing reader prerequisite before workers launch while worker `--cards` stay narrow.
- `impl-verify --reader-adjudication` with `tools/round_evidence.py historical-adjudication`
  adjudicates a legacy closure lacking a protected receipt; the IV it yields is closed by the next
  direct-only replan's card (`HistoricalTargetIVProvenance`), with no operator decision row.
- Verification reports gain prospective `## Reader adjudications`, `## Global checks` and
  `## Carried target IVs` sections; re-emitting a carried IV is refused before publication.
- `references/protected-delivery-evidence.md` `## Full-gate evidence` owns the full-gate rule.
  `tools/round_evidence.py gate-reuse` (`full-gate-reuse-v2`) compares committed trees only: every
  changed tracked path is a gate input unless the target gate's owner commits
  `.plumbrule/full-gate-boundary.json` (`plumbrule-full-gate-boundary-v1`) declaring lifecycle
  prefixes the full gate never reads, unchanged since the run. The verifier reuses the
  orchestrator's `Final tests:` run only when it exits 0 and the report records the same command,
  runtime, tool versions and environment; otherwise it runs both gates. Draft preflight refuses a
  stale ``reused from `<R>` `` PASS through the same check.

### Changed

- Claude routing moves to Opus 5.5 (`claude-opus-5-5`): `high` runs at `max`, promoted `standard`
  at `xhigh`. The Codex column is GPT-6 (`high` Sol → Astra, `standard` Luna → Sol, `economy`
  Luna), and the `.claude/settings.json` launch grants name `gpt-6-*` models.
- `impl-guide` traces each requirement to its production caller and keeps its meaning and
  cardinality in a counting DoD; `impl-verify` follows material callers through failure and
  recovery, and a contrary green test, counterexample or admitted limitation prevents `verified`
  unless an operator decision narrowed the requirement.
- `guide-me` accepts several decisions per reply and answers the questions beside them; a chosen
  approach never approves content the operator has not seen.
- Managed probes admit contained hard links inside the managed checkout.
- `tools/context_budget_rerecord.py --advance-provenance` accepts one measured mandatory-path mover;
  context, skill-size and coverage ceilings are unchanged.

### Fixed

- Writer receipts are checked against every attempted card, `docs/plumbrule/` alias paths compare
  by canonical identity, and a replaced implementation report no longer consumes a delivery round.
- Carried historical IV copies reconcile to one identity instead of inflating the open set, and
  descriptive Global checks annotations no longer stop a cycle at `GLOBAL_GATE`.
- A verification records a measured outcome for a previously verified card whose declared scope
  changed, instead of forcing `not checked`; a downgrade still needs its IV.
- `references/finding_guard.py` no longer rejects immutable committed implementation reports over
  their historical `Attempted card subset`: the field and its three-way equality bind only a report
  not active at HEAD (untracked, staged-new, a draft, a committed Handoff-less stub, or any report
  without a HEAD).
  Committed history's attempted set is its Card results in every consumer, `round_close.py resume`
  included, so `open`, `check`, `cards`, `closed` and `progress` work on older report shapes.

Validation, real-runtime evidence and the unchanged read-only Asystent boundary are recorded for
[round 12](docs/diagnostics/20260921-round12-toolkit-repair.md),
[round 14](docs/diagnostics/20260922-round14-toolkit-repair.md),
[round 16](docs/diagnostics/20260923-round16-toolkit-repair.md) with its
[verifier cases](docs/diagnostics/20260923-verifier-behaviour-cases.md), the Claude terminal
[owner](docs/diagnostics/20260923-claude-terminal-op16-repair.md) and
[bootstrap](docs/diagnostics/20260923-claude-terminal-bootstrap-repair.md),
[post-round 18](docs/diagnostics/20260924-post-round18-toolkit-repair.md), and the
[gate-reuse and committed-report repair](docs/diagnostics/20260925-0122-gate-reuse-and-committed-report-repair.md).

## [15.1.0] - 2026-09-20

### Added

- Scoped outcome can measure a current verification report's explicitly verified subset while
  other cards remain dirty. Closing reuses achieved evidence only when declared scope files have
  not changed; ordinary EFF findings remain queued work.
- Ponytail's bounded review and implementation guidance is integrated through on-demand references.
- Full package preflight composes the existing phase, context, source and ownership validators
  before emission and replay. A metadata-correction successor preserves exact predecessors,
  unchanged requirements and historical attempt cost without importing verdicts.

### Fixed

- Active skills, generated Goal prompts and phase documentation now agree with the executable
  dirty-card-first order: repair on the current guide, retain open IVs, then replan after cards
  are cumulatively clean. Unsupported unlimited budgets refuse at intake.
- Final reviewed card scopes are checked against recomposed agent ownership before launch;
  adding a required product callsite cannot retain stale execution lines.
- Independently adjudicated measurement corrections retain their exact source and verification
  chain instead of restoring rejected whole-stdout or recursive-state readers.
- Report preflight checks required readings and the committed report's real writer receipts
  before independent verification. Evidence-only repairs preserve authorship and history without
  inventing product changes or findings closure.
- Repeated review context uses bounded on-demand readers; editable-report preflight catches
  structural failures before publication. Context and skill-size ceilings remain unchanged.

Validation and the read-only asystent-2 replay boundary are recorded in
[`docs/diagnostics/20260920-1728-asystent-cycle-repair.md`](docs/diagnostics/20260920-1728-asystent-cycle-repair.md).

## [15.0.0] - 2026-09-10

### Added

- `tools/lifecycle_gate_dispatch.py --commit-index --message-file` — the checked verbatim commit
  route (`admitted-commit-v1`) that refuses a missing message, an empty declaration or an index
  that differs from the declaration; `tools/codex_wave.py`, `tools/round_close.py` and
  `tools/wave_driver.py` take it for the producing, integration and final commits.
- `tools/review_evidence.py` — a stateless Git-backed measurement of the reviewed diff
  (`review-diff-measurement-v1`) and the `review-evidence-v1` record binding four Karpathy
  judgments and per-block comment decisions to exact base/head blobs; implementation, verification
  and review reports carry it under `## Diff review evidence`, and the report gate recomputes it.
- `tools/round_close.py progress` and `observe --progress-render` — the full derived progress
  display `progress-status` publishes, read from committed lifecycle artifacts and the guard.
- The protected dispatch payload route: `tools/context_packet.py protected-payload` writes the
  complete bound prompt and its `protected-payload-binding-v1`; `tools/codex_thread.py
  --task-class verification --prompt-file --payload-binding` recomputes both immediately before the
  transport call; `tools/protected_runtime_record.py` emits and validates
  `direct-protected-admission-v2` with `dispatch_payload_binding`.
- The creation-ownership reader now runs on staged-new and newly committed guides through the
  dispatcher's target-root binding, with a self-invalidating historical boundary.
- Managed probes admit real `node:test` titles and score real TAP output; `brain-memory` validates
  session YAML with a safe parser, resolves local provenance refs and returns bounded current
  retrieval with reverse supersession.

### Changed

- **BREAKING — `hooks/pre-commit` refuses an ordinary commit of the toolkit's own source.** It
  asks the dispatcher for the staged plan on every commit, refuses every path classified
  `executable` by naming both admitted routes, and fails closed when its interpreter
  (`PLUMBRULE_PYTHON`, else `python3`) cannot derive the plan. Documentation and foreign-project
  commits stay ordinary.
- **BREAKING — new verification reports must carry a plaintext-bound
  `direct-protected-admission-v2` record**, and new implementation, verification and review
  reports must carry a Git-recomputed `## Diff review evidence` record; legacy committed reports
  stay readable and gain no new claim.
- Resumed budget accounting derives the spent attempt count from committed continuous-ledger
  evidence when historical verification links are incomplete, without importing a verdict.
- The line-prefix comment approximation reads hash-comment languages by a leading `#` alone; a
  shell glob no longer opens a C block comment.

### Fixed

- The wave-2 root integration repaired thirteen post-rule prose-presence assertions, the memory
  recall reader's quoted recipe literal, the skipped-guide boundary reader and the credited-file
  swap control's delta sign, all found by the first whole-tree run; no assertion, guard or floor
  was removed.

## [14.0.0] - 2026-09-07

### Removed

- **BREAKING — `design-prototype` now lives in its own `design-prototype-skill` repository.**
  The embedded skill, its Node/browser test stack and its `.fig` pipeline have left this toolkit;
  README and project guidance point to the split repository.

### Fixed

- Committed lifecycle reports now validate their toolkit version against `version.txt` at each
  report's own adding commit. A staged-new report with no adding commit still validates against the
  live tree, so a later release bump no longer makes immutable historical reports fail the gate.

## [13.0.0] - 2026-09-06

### Changed

- **The reasoning-tier default is `standard`, and `high` needs a recorded failure or a written
  architectural reason** (`impl-guide/SKILL.md`, operator decision `D-15`): "when uncertain, prefer
  the stronger tier" was a default in disguise that tiered 12 of 14 round-7 cards to Opus; the
  promoted rung and the retry ladder are the escalation path.
- **`declare` refuses a harness alias for a non-Codex call** (`DECLARED_MODEL_IS_AN_ALIAS`): the
  model of a Claude-harness launch is declared by its canonical identifier, never translated.
- **A probe or a read-only listing launches without a guide wave**: `record_launch` accepts a probe
  context naming no guide, records `provenance: probe` with the resolver's pair, allocates its own
  inventory and declares nothing; `codex_thread.py --list-threads` shares the form.
- **The Codex `high` row gains its promoted rung** (Sol → Astra) and the probe task class routes to
  `economy` (Luna at its strongest accepted effort), by operator decision `D-11`.
- **`references/finding_guard.py` refuses a new `## Expected effects` row whose cell count is not
  four**, so a raw bar inside a `Read how` cell can no longer ship an unreadable closure; `discharged`
  admits one card ref in the sole-planning-card case.
- **A DoD bullet never pins a repository-global count** (`impl-guide` Step 3 and its reader).
- **A minute-stamped artifact is declared by its directory boundary**; the ownership reader's
  admitted forms are written where planners read them.

### Added

- `tools/codex_wave.py close` and `close --integration`: producing commit → tree equality →
  cherry-pick, then integration capture → collect → wave gate → tier honouring, in one tool.
- `tools/round_evidence.py admitted-state --probe`: the pre-launch admission check without a
  verifier native record.
- `tools/concurrent_test_run.py` ends every run with the `Failing records:` block, so a regression
  inside a permanently red module is visible.
- The lifecycle-glob selector sweep and the control-key scope reader in
  `tests/test_falsifiable_card_contract.py`.

### Fixed

- The socket fixtures bind a one-byte relative name from a `chdir`-ed temporary directory and the
  client takes `--socket`/`CODEX_APP_SERVER_SOCKET`, so a long temporary root no longer fails
  `AF_UNIX path too long` or writes under `$HOME`.
- The published `npm audit` policy check is green under Node 22 (seven advisories resolved, `qs`
  held by an override, one reviewed exception with owner, reason and expiry).

## [12.0.1] - 2026-08-27

### Fixed

- **`outcome-review` and `redo-code-review` now state the launched-sub-agent requirement 12.0.0 gave
  `impl-verify`.** Both mandate `references/runtime-execution.md` → `## Protected independent
  admission`, whose `direct_launch_receipt` is a code-owned artifact of the launch itself, and
  neither fresh-session section said the run had to be launched — so a run satisfying either skill's
  words inline still failed the contract it invokes. Emitted as
  `docs/audits/operator-findings-20260827-1404-learning-ingest.md#OP-01` and closed by the `landed`
  row in `docs/audits/operator-findings-20260827-1554-op-01-landed.md`.
- **The guard that pins that rule no longer reads one file by name.** It opened
  `impl-verify/SKILL.md` directly, which is why the rule stayed unstated in two sibling skills for
  the four days after it landed there. `test_every_admission_mandating_skill_requires_a_launched_sub_agent`
  derives its subject set from the tracked skill inventory crossed with the contract heading, with a
  floor so a derivation that stops matching cannot pass with zero subjects. The single-file
  assertion is kept beside it: committed implementation and verification reports name it as their
  probe evidence, so renaming it would orphan their record.
- `redo-code-review/SKILL.md` is byte-neutral across this change (18,582 B before and after) — the
  added rule is offset by dropping an explanatory clause `impl-verify` does not carry either, plus a
  line that restated the frontmatter description and the H1 above it. No recorded context maximum
  moved.

## [12.0.0] - 2026-08-27

### Changed

- **BREAKING — `impl-verify` must run through a freshly launched sub-agent.** Its fresh-session
  paragraph now requires a launch call carrying explicit model and effort selectors that call
  accepts, and the retained launch receipt. An inline top-level session satisfied the previous
  wording and could never satisfy `references/runtime-execution.md`'s receipt requirement: with zero
  launch calls there is no agent transcript, so `accepted_model`, `accepted_effort`, `issued_at` and
  `no_history_run_id` have no source and admission blocks. Measured: one whole verification round and
  a repair round whose code changed nothing. The offsetting trim keeps the file inside its 33,000 B
  payload target.
- **BREAKING — the `pre-admission-blocked-v1` form carries a mandatory missing-coordinate field.** A
  blocked report must now name the exact admission coordinate that was unavailable. The shipped form
  previously permitted only `Commit` and the `Protected admission` marker in `## Verification
  moment`, pinned card Evidence and Handoff `Next` to constants, and forbade other prose — so it
  structurally could not satisfy `docs/specs/cutover-and-speed-20260824-2105.md:140` (decision D9),
  which requires a missing key be "recorded and blocked by name … never a whole-contract 0% block".
  That sentence had never reached `references/runtime-execution.md`. The guard derives its subject
  set against a boundary commit, so the one already-committed blocked report stays valid and the
  immutability guard does not deadlock.
- The advisory calibration's Codex `economy` row resolves Luna at its strongest accepted effort,
  replacing `xhigh`/`medium`. On the Codex route `economy` and `standard` therefore resolve to the
  same model at the same effort; the Claude column is unchanged, and Haiku 4.5 still takes no
  `effort` parameter. This reverses the researched choice
  `docs/audits/operator-findings-20260803-1055.md#OP-02` made when it created the tier, at operator
  instruction, and the `standard` row is byte-unchanged.
- `references/runtime-execution.md` gained a dated runtime record map inside `### Direct
  protected-admission record`: per runtime, where the launch receipt and the writer terminal record
  live and which fields carry the contract's values. The route previously existed only in committed
  verification-report prose, so each verifier re-derived it or blocked. No vendor-model slug appears
  in it; the existing sweep still confines those to the advisory table.
- The admission section states that no commit may land between the writer barrier and admission,
  because any such commit becomes the admitted HEAD and no writer row can then satisfy
  `final_head == expected_base == admitted HEAD`. Measured: a verification report's own commit
  violated it and forced an extra round.

### Fixed

- Firestore message documents are bounded at the rules layer: an exact key allowlist, a bounded
  `body`, an affected-key allowlist on update, and a server-timestamp `createdAt` compared against
  `request.time`. Threads validated their anchor exhaustively while messages validated only
  authorship, so an authenticated reviewer writing straight to the REST API could attach arbitrary
  fields, a body up to Firestore's document limit, and a forged `createdAt` that reorders every
  thread. Browser and Admin writers moved to `serverTimestamp()` accordingly.
- The published gate block states its Node 22 precondition immediately above
  `python3 tools/concurrent_test_run.py`. The first command shells out to `node` and fails on any
  other major, while the only Node-22 notes sat beside the npm commands far below.
- `docs/tech-debt.md` no longer describes the deleted `lineage` package: its read instruction ran a
  file that does not exist and its `## Skills` section documented an incident template that is not in
  `start-impl/SKILL.md`. `session-wrap-up` routes overflow items there, so every fresh session was
  appending to a document whose every executable instruction failed.

### Added

- A contract test asserts every declared `[project.optional-dependencies].dev` pin against the
  installed version, deriving the subject set from the manifest. Nothing previously checked that the
  toolchain running the gate was the pinned one, and CI installs the pins while a drifted local
  toolchain formats differently.
- The gate block's Node-22 line has the same three guards its sibling comment lines carry — a named
  constant, a presence assertion, and a removal-mutation row. Byte-identity across the three copies
  guards divergence, not deletion from all of them, so the line could be removed everywhere with
  every gate still green.

## [11.0.0] - 2026-08-25

### Changed

- **BREAKING — the distribution is named `plumbrule`.** `pyproject.toml`'s `name` moved from
  `claude-skills`; anything resolving the project by the old name no longer finds it. Skill
  directory names, `install.sh` and every invocation are unchanged.
- **BREAKING — the published Python gate no longer opens with `unittest discover`.** The
  documented block now starts at `python3 tools/concurrent_test_run.py`, which runs one process
  per test module, each under its own `coverage run --branch`, and combines them into the single
  dataset the four `coverage report --fail-under` commands read. A fork that keeps the old first
  line still runs the suite but no longer runs the gate this repository publishes. All four
  copies — `CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml` — stay
  byte-identical. Measured whole-block wall clock 2,162 s to 370.8 s; slowest single module
  71.4 s to 14.97 s; git processes spawned by the suite 2,950 to 672.
- **BREAKING — `stall`, `bound` and `gate` are each named a `BLOCKED` terminal state, and each
  owes the operator a walkthrough.** A blocked `review-cycle` turn now ends by producing the
  `guide-me` walkthrough in the reply and copying it into the ledger, naming `guide-me/SKILL.md`
  by path. Only `floor met` is not blocked. A loop that previously stopped with a ledger alone
  now stops with a decision table the operator can answer.
- **BREAKING — the cycle-wide delivery-round bound is plan-selected and frozen in the emitted
  plan.** `begin_implementation_attempt` reads it before agents run; the default remains 5.
- Every lifecycle report is gated on its own **staged** bytes before commit
  (`tools/lifecycle_gate_dispatch.py`). A content-level gate reads `git ls-files`, so an unstaged
  report was invisible to it and a defect inside the report itself could ship uncaught.
- Context-budget ceilings raised: `review` 79,000 to 124,000 B, `delivery` 111,000 to 137,000 B,
  `experience` 130,000 to 144,000 B, `memory` 85,000 B. `design` is unchanged.
- No `candidate-*` route, shadow arm or opt-in flag exists. The eight V3 optimization candidates
  introduced during this span each ended as the executed default or were deleted with their
  harness; the shadow apparatus that carried them (three tools and three test modules, 17,332
  lines) was introduced and deleted inside this same span and never appeared in a release.

### Added

- `session-learnings` and `ingest-learnings` — an evidence-only session retrospective, and the
  route that derives learning decisions from Markdown and promotes eligible entries through an
  ordinary source report. Neither starts delivery. The toolkit now discovers 29 skills.
- `tools/concurrent_test_run.py`, `tools/context_packet.py`, `tools/git_spawn_census.py`,
  `tools/lifecycle_gate_dispatch.py` and `tools/review_route_plan.py`.
- `tools/git_spawn_census.py` counts git spawns in-process and **refuses** rather than reporting
  a zero it did not measure: it proves the counter is live against a canary first, then exits 2
  with `measured: false` when the module will not load, collects no tests, or spawns nothing at
  all. A reading that counted nothing is an error, not a result.
- Lossless context packets for launched workers, with `full-prefix` plus complete originals as
  the default route and digest revalidation after recovery.

### Fixed

- The context-ceiling fixture derived its own expected value, so the guard meant to catch an
  unjustified re-flooring recomputed the number it was checking and could not fail. The
  self-derivation is deleted; recorded ceilings are now compared recorded-against-recorded.
- `tools/review_route_plan.py` passed a bare `str` where a `Sequence[str]` of refusal reasons was
  expected, so one refusal rendered as 32 one-character "reasons".
- `finding_guard.py open` prints `Emitted` and `Severity` columns and an oldest/newest line,
  reading severity from each table's own header and the date from the report's own minute stamp —
  no clock, no mtime, no git call, so the same tree prints the same table on any day.

## [10.0.0] - 2026-08-20

### Changed

- **BREAKING — `session-wrap-up` no longer pushes unconditionally.** Phase 1 pushed on every run;
  it now pushes only on an explicit request and otherwise leaves the commit local and says so.
  Anyone who relied on the wrap-up publishing their work will find it local. `IMPL-14` of the
  operator-experience delivery, and the reason this release is major.
- `impl-verify`'s section 2c asks whether a sampled test *can fail* rather than whether one exists,
  and samples to find out — the existence check is kept, its sufficiency removed.
- `start-impl` gains a mandatory card walk over every point of both card lists, recording the test,
  the falsifying product change, and the result of applying it.
- The `impl-guide` card template asks each `Edge cases` / `Test scenarios` point for a falsifiable
  claim rather than a circumstance, with `"not testable, and why"` as the one other legal shape.
- Both delivery leaf skills branch on an active Review Cycle `run`: `start-impl` returns its handoff
  to the parent, and `impl-verify` refuses a same-session run instead of warning and proceeding.
- The per-file `SKILL.md` target rose 30,000 → 33,000 B with its measurement recorded beside the
  constant. `HARD_CAP_BYTES` is unchanged at 50,000.
- The `review` and `delivery` context-budget ceilings were re-floored to 79,000 and 111,000 B, and
  the delivery maximum changed hands twice — `review-cycle` → `impl-guide` → `impl-verify`.
- `review-cycle` no longer owns the operator-findings template; `operator-brief` does, and
  `review-cycle` moved to `delivery.gaps` because it emits no source report of its own.

### Added

- Seven skills, taking the toolkit from 20 to 27: `operator-brief`, `toolkit-help`, `guide-me`,
  `handover`, `pragmatic-review`, `progress-status`, `memory-curate`.
- `references/goal-loop.md` gains an adopt-in-place continuation for an attempted guide carrying no
  Goal tuple — the route 56 of 70 committed guides needed and did not have.
- `tests/test_falsifiable_card_contract.py`: 27 assertions across six classes, each proven
  non-inert by its own revert probe.
- A finding-class glossary in `references/review-lifecycle.md`, derived from `FINDING_TOKEN`.
- The rule that batched revert-probe specs must target disjoint assertions, with an isolated
  re-run as the resolution for an ambiguous attribution.
- A statement, beside every documented gate block, that coverage answers whether a line executed
  and never whether anything would notice if it stopped working.
- `docs/proposals/` as a proposal-only artifact location outside the lifecycle directories.

### Fixed

- The no-history dispatch is now named where the orchestrator reads it, and the sequential fallback
  states it never covers `/impl-verify`, `/outcome-review` or `/redo-code-review`.
- The always-read shared-memory cost figure was re-measured 23 kB → 46 kB and dated.
- 583 MB of agent-worktree residue reclaimed: 27 worktrees, 27 tags, 27 branches.

## [9.0.0] - 2026-08-18

### Added

- `tests/node_runtime.py` resolves a `node` executable and skips — never fails — off major
  22, routing all four Python subprocess sites that shell out to `node`; `markdown-toolkit`
  now pins Node 22 in CI too, and the hardcoded, nonexistent-on-this-host
  `/opt/homebrew/opt/node@22/bin` prepend that silently resolved ambient `node` is gone.
- `tests/test_binding_behaviour_claim_contract.py` derives the checkout estimator's shape
  set from `references/scratch_workspace.py` by AST, floors it at 8, and classifies each
  shape differentially against a control repository — so a stale CLAUDE.md disposition
  claim is a red suite instead of a fifth cycle on the same class.
- `design-prototype/tools/test/quality/nested-gate-contract.test.js` pins the nested
  Node-suite determination now recorded in `design-prototype/tools/README.md`'s `## Node
  coverage evidence`: three full-suite runs per `npm run test`, both nested hops blocking
  their own event loop, and the browser-backed `panel-controls.test.js` tests as the
  measured long pole.
- `tests/test_lightweight_contract.py` derives the coverage `--include=` floor from the
  published gate block and the tracked module inventory instead of trusting a hand-written
  literal that no test reconciled against disk.
- `tests/test_report_content_contract.py::ChainHeadInImplementationReportsTests` guards an
  implementation report's `Previous verification-chain head` cell against the same-guide
  contract `start-impl/SKILL.md` already states, closing the gap that let 5 of 62 tracked
  reports violate it undetected.

### Changed

- **BREAKING.** The lossless guard (`references/finding_guard.py`) now denies Git hooks
  and lazy fetch structurally (a `core.hooksPath` override to the platform null device,
  `GIT_NO_LAZY_FETCH=1`) instead of naming one execution surface at a time, and refuses —
  naming the driver and the path — a guarded path that carries a declared `filter`
  attribute or a nested repository under the guarded trees. A target-repository
  configuration that previously let the guard print `ok`/exit 0 while a configured program
  executed, or let a rewritten committed report read as clean, now returns a named
  refusal and exit 1.
- The managed probe child's bound now reaches the whole process group it launched, not
  just the direct pid: SIGTERM, a named grace constant, then SIGKILL, reaped by a bounded
  drain before `close()` runs; a teardown failure on that path is surfaced instead of
  silently swallowed while the operator reads the bound as cleanly enforced.
- `runCoveragePackageCommand`'s nested `npm run test:coverage` now carries a named
  `COVERAGE_PACKAGE_BUDGET_MS` (300000 ms) bound with `detached: true` and group-kills the
  whole tree on expiry instead of leaking the orphaned coverage process; the documented
  quality-gate block now discloses, immediately above `npm run test`, that this command
  spawns that nested run on Node 22 and what its bound is.
- `_ident_worst_case` corrected to `size + (size // 4) * 43` — Git's real `$Id$` expansion
  is four bytes to forty-seven (`$Id: <40 hex> $`), not the five-to-forty-one the
  docstring previously claimed — and `_TRUSTED_MUTATION_CONFIG` now neutralises
  `submodule.recurse` so a repository-local `true` no longer fails `reset --hard` with
  `fatal: could not reset submodule index` after the checkout already landed on disk.
- CLAUDE.md's `## Current state` estimator passage now states what the code does — every
  shape is neutralized, bounded, or admitted, none refused by name — under a new
  `### Checkout estimator dispositions` subsection that the new differential guard checks
  on every run, rather than a hand-written claim three prior cycles already had to correct
  once each.

### Fixed

- CLAUDE.md and CHANGELOG.md's `[8.2.0]` entry claimed custom filters, LFS smudge,
  `working-tree-encoding` and `core.sparseCheckout` "still refuse by name", and that
  `core.sparseCheckout` was "the one upgrade path where an operator must change something
  to keep a previously-'working' probe going". None of the four is refused at HEAD — all
  four are neutralized, bounded, or admitted — and the claim was falsified by the very next
  commit of the session that wrote it. The passage now names
  `ScratchWorkspace._assert_required_paths_materialized` as what actually flags a sparse
  checkout's real risk after allocation, and a differential guard checks the correction
  against production on every run.

## [8.2.0] - 2026-08-17

### Added

- Coverage floors for `references/scratch_workspace.py` (78%) and
  `references/review-cycle-phase-contract.py` (85%) in all four published copies of the quality-gate
  block. Before this, 3,276 of 4,522 measured statements carried no floor at all, and the least
  covered of them was the module that runs `git clean -ffdx` and `worktree remove --force` against
  the operator's repository.
- The strict `mypy` gate now opens every module under `references/` as well as `tools/` — 4 source
  files became 6. Both newly covered modules passed `--strict` unchanged, so the gate had been
  declined at zero cost.
- `tests/test_version_consistency.py` derives every code-span `test_*` identifier named in
  `CLAUDE.md`, `AGENTS.md` and `README.md` and asserts each resolves to a test defined under
  `tests/`. A stale test name in the binding instruction file is now a red suite rather than an
  instruction that sends an agent looking for something that does not exist.
- `run-probes --timeout` reaches the sandboxed child, and every subprocess in the managed-probe
  module carries an explicit bound with a written rationale.
- `tools/probe_runner.py` records the baseline's collected-test count beside the probed one and
  prints `ran=<probed>/<baseline>`. A mutation that shrinks the collected set without erroring is
  refused instead of reported `green-control`.

### Changed

- The checkout estimator bounds what only changes materialized size instead of refusing it. A
  repository whose `.gitattributes` begins `* text=auto` — the most common line there is — now
  allocates and probes, with a CRLF worst case in the recorded `method`; submodule entries are
  counted as empty directories. Only transforms Git metadata cannot bound still refuse by name:
  custom filters, LFS smudge, and `working-tree-encoding`.
- **Behaviour change worth reading before upgrading:** a repository with `core.sparseCheckout`
  enabled is now refused by name. Previously it was not read at all, so the estimate silently
  described a tree that never materialized. A probe that appeared to work on a sparse checkout will
  now stop; disable sparse checkout for the probe, or the recorded estimate is wrong by however much
  the cone excludes. This is the one path where an operator must change something to keep going, and
  it is a fail-closed correction rather than a lost capability.
- The managed probe child gets a child-local directory holding only a `git` symlink on its `PATH`
  instead of the whole developer `bin`. On a stock Xcode host that directory also carried a
  `python3`, which shadowed the operator's interpreter and made every documented
  `python3 -m unittest …` probe crash at import and report `refused / baseline-uncollected` — an
  error that named the probe author rather than the environment.
- `references/review-lifecycle.md`, `start-impl` and `impl-verify` now state that the managed child
  boundary is macOS-only and that the route refuses before allocation on any other host. The
  entrypoint contract suite carries the platform guard its sibling already had.
- `CLAUDE.md` and `README.md` no longer restate skill-payload exemption counts or byte figures; they
  name `tools/skill_payload_budget.py`, which fails when its own recorded figure drifts.

### Fixed

- `finding_guard.py` ran `git` with the target repository's configuration live, so a
  target-controlled `core.fsmonitor` program executed while the guard printed `ok` and exited 0.
  This is the command every lifecycle skill runs *inside* the audited project. The same mitigation
  had landed in the managed-probe module one day earlier and was never carried across; it now shares
  the `core.fsmonitor=false` constant, and `tests/test_foreign_repo_gate.py` carries the
  hostile-configuration case it previously lacked.
- A `## Handoff` written with `*` or `+` — two of CommonMark's three bullet markers — parsed to zero
  fields, so the whole report left the lifecycle graph and `check` still exited 0. Silent, total
  loss in the component whose stated job is preventing loss.
- `finish_outcome` was the only public phase transition with no terminal guard, so a run already
  `BLOCKED` by stall resumed through `EFFECT_PLAN` and reached `success` with its terminator still
  recorded. `declare_success` now also refuses whenever a terminal reason is set.
- The direct-origin target-IV replan arm reset `target_open_refs` to two refs without the
  precondition both sibling arms enforce, silently dropping a still-open planned finding from the
  target subset before the run declared success.
- A stale lease whose checkout directory no longer existed was preserved forever and then refused
  every future allocation for that repository, with no repair inside the toolkit's own rules. So did
  a teardown whose `git clean -ffdx` failed on a directory a probe child left unwritable — reachable
  with no external actor at all. Both now recover.
- Capacity admission walked live peer worktrees and escalated any transient `lstat` miss to a hard
  refusal, so one owner's ordinary activity refused an unrelated peer; and the post-allocation guard
  compared a root-wide byte delta against a single owner's estimate, tearing down a valid checkout
  under a refusal that asserted something untrue.
- `SIGINT` during allocation escaped the cleanup path and leaked the checkout, contradicting the
  documented release-on-interrupt contract.
- An unresolvable `git` binary escaped `_git`'s documented error channel as a raw traceback.
- `_read_markdown` ran full CommonMark inline tokenization whose output it never read. A second
  parser instance with that rule disabled now serves it, pinned by a corpus-equivalence test over
  every tracked artifact; the library-preset pinning of the original instance is untouched.

## [8.1.1] - 2026-08-15

### Added

- `scratch_workspace.py run-probes` is the sole toolkit-resolved production entry point for
  mutation probes. It executes the child runner only through `ScratchWorkspace.run()` and emits
  owner-local closeout plus post-join audit evidence.

### Changed

- Active implementation, verification, and lifecycle instructions now use the same fixed
  `run-probes` grammar, explicit capacity limits, role-qualified owners, and post-join audit order.

### Fixed

- Admission estimates pinned tracked materialization and declared live inputs before allocating a
  worktree, refusing unsafe transforms, LFS, sparse inputs, invalid probe semantics, and cap or
  reserve violations without allocation.
- Exact relocation recovery, hook and attributes isolation, multi-owner closeout, and foreign
  source controls now fail closed under adversarial probe conditions.
- Retired executable clone and direct child-runner approvals are removed from the active permission
  boundary and guarded against equivalent spellings.

## [8.1.0] - 2026-08-15

### Added

- `ScratchWorkspace` provides detached, exact-SHA Git worktrees for managed mutation probes with
  typed leases, conservative stale recovery, and a registry-derived bloat audit.
- `impl-verify` now requires each prospective IV `Read how` cell to be independently executable or
  name a reader and observable, including a fresh fixture/root when the reading needs one.

### Changed

- `start-impl`, `impl-verify`, and the lifecycle contract use the managed worktree route for probe
  isolation; no clone route, marker authority, or shared Git configuration mutation remains.

### Fixed

- Teardown cleans owned checkout metadata before exact Git removal, revalidates the registry row,
  and fails closed on physical or registry residue without deleting foreign root metadata.

## [8.0.0] - 2026-08-12

### Added

- `landed` is a third `## Finding decisions` word, for a finding whose defect was repaired by a
  direct commit outside the cycle. It carries three mandatory tail cells — `Delivery commit`,
  `Read how`, `Value at decision` — and the checker resolves the commit in the repository rather
  than accepting a commit-shaped token. `outcome-review` re-reads its reading, so the cells are
  structural rather than an unchecked claim. It is no exception to the planned-work rule.
- `finding_guard.py open` prints `Emitted` and `Severity` columns and an oldest/newest tally, so a
  live defect is distinguishable from an old note. Severity is read from each table's own header and
  carried verbatim; the date comes from the report's own minute stamp, with no clock or Git call.
  It closes and expires nothing.
- `references/untrusted-content.md` states that a project instruction file reaching an agent as
  injected context may lag the tree, and must be read from disk before it is judged.

### Changed

- **BREAKING.** The invocation-interface gate is open and its bootstrap scaffolding is retired.
  `/impl-verify {guide} {impl-report}` and `/start-impl {guide} {repair IDs} {verify report}` are the
  only forms; the one- and two-argument variants and both printed preludes are gone. The gate's own
  condition — two interface cards independently `verified` plus a green phase-contract suite — was
  met on 2026-08-08.
- **BREAKING.** A session note is now unconditional. `session-wrap-up` and `brain-memory` no longer
  judge a session unworthy of one; with a configured vault the session ends with exactly one note,
  and only its content varies. The managed pointer block and both `SessionStart` hook templates say
  the same, so re-run `brain-memory/setup/setup.sh` to propagate it.
- `impl-guide`'s recurrence gate gains a third arm: two consecutive cycles that changed only the
  lineage's own reports, guides and ledger stop and ask the operator. The first two arms cannot see
  that shape, because such a lineage converges every subject it names.
- `impl-verify` points at the coverage-substitution rule that `references/quality-feedback-loop.md`
  already owns, carrying the precondition a bare pointer drops: the two commands must match on
  environment, not only on code and configuration.

### Fixed

- **BREAKING.** `## Card results` and `## Card verification` now refuse an abbreviated or bare card
  ref by name, as `## Finding decisions` always has. Such a row previously recorded no outcome
  silently, leaving the card open against an immutable report while the only visible error named the
  Handoff.
- A decision row conflicting with a planned card is stripped from the derived decisions instead of
  only raising an error, so a refusal can never double as the closure it refuses. Latent, because
  both CLI paths already failed closed.

## [7.3.0] - 2026-08-09

### Added

- `design-prototype` now turns its canonical product contract into a traceable implementation
  specification and an `IMPLEMENTATION_READY` package for web and Flutter delivery planning.
- Stakeholder comments can admit exact, verified reviewer email domains through generated Firestore
  rules while retaining exact owner-only deletion.

### Changed

- Review Cycle counts one `delivery_round` per admitted implementation attempt followed by a fresh,
  independent verification; guide, outcome and execution waves do not consume the five-attempt bound.
- Target-IV replanning uses finite typed provenance to retain only the current IV and its exact source
  work, preserving Markdown-authoritative closure without a second state store.

### Fixed

- Screen comment controls mount only inside the prototype panel, stale asynchronous initialisation
  cannot recreate listeners, and constrained mobile popovers avoid covering the controls.
- Process-group tests, immutable report metadata and target-IV carry-forward all fail closed on the
  evidence that previously could be lost or misclassified.

## [7.2.0] - 2026-08-07

### Added

- Review Cycle now has two explicit change entries: reference-backed `capability` and reference-free
  `direct-change`; the bounded handoff, target lineage and scope gate are contract-tested.
- `design-prototype` supplies anchor-first stakeholder comment controls with exact owner-only deletion
  across browser, Admin and Firestore boundaries.

### Changed

- `outcome-review` distinguishes a settled historical Class-B baseline from a repairable effect and
  provides proposal-only handling for legacy historical EFFs.
- CI and the published quality-gate command retain npm audit stdout, stderr and exit provenance, and
  native coverage measures under Node.js 22 exactly.

### Fixed

- Npm-audit evidence now fails closed while distinguishing clean, vulnerable, unavailable and invalid
  input; audit observation is reconciled with captured exit status and the bounded current npm 11
  outage envelope.
- Node version-specific V8 instrumentation can no longer appear as a product coverage regression.

## [7.1.1] - 2026-08-07

### Fixed

- Lifecycle evidence is now evaluated from one reader-visible representation: HTML comments and
  real strikethrough text cannot create, close or rename findings, while literal `~~~` fence
  markers remain visible. The guard applies the rule consistently to headings, Handoff fields,
  finding references and active-state detection. [CR-01] [CR-03]
- Prototype refresh preview commands declared in `prototype.json` now require explicit operator
  opt-in through a command-line flag or environment variable on both refresh routes. [CR-02]
- CI contract tests parse the checkout base assignment as a bounded shell-token subset and reject
  shell expansion, substitution and comment-based broadening before accepting the four supported
  literal forms. [CR-04] [CR-05]
- The v12 implementation plan and its independent verification close the six critical references
  without weakening the existing test floors. [CR-06]

## [7.1.0] - 2026-08-07

### Added

- `learn-project` now returns a minute-stamped structured discovery record: every `facts[]` entry
  carries opened `path:line` evidence; `gotchas[]`, `gaps[]` and `injection_attempts[]` preserve
  inversions, absences and hostile text without promoting uncertainty to fact. [OP-02]
- Discovery branches at a stated, falsifiable tracked-file threshold: large trees fan out into
  disjoint slices while small trees retain the sequential path. [OP-01]
- Fan-out records are reconciled by evidence before writing; unresolved contradictions become
  explicit gaps rather than competing claims in generated context. [OP-09]
- Discovery artifacts now state opened versus tracked files, unvisited areas, and a numeric
  pre-spend session cost with current-turn operator opt-in. [OP-10]
- Existing `AGENTS.md`, `CLAUDE.md` and `CONVENTIONS.md` are treated as claims and receive evidence
  verdicts (`CONFIRMED`, `PARTLY_WRONG`, `WRONG`, `UNVERIFIABLE`) under `docs/context/`. [OP-04]
- A validation command is executed before it reaches generated `CLAUDE.md`; a failed local command
  is a disclosed `CI-only` limit with its observed result, not a claimed green gate. [OP-05]
- Missing or wrong runtimes are derived from lock-file constraints, with manifest divergence carried
  as evidence instead of installing from the manifest range alone. [OP-06]
- Generated context now has a two-level, lossless output and a reconnaissance-commit stamp; the
  shared template defines the split criterion and explicitly permits provenance without weakening
  its volatile-state rule. [OP-03] [OP-08]
- The shared quality fallback now distinguishes a CI-only test suite from absent test infrastructure.
  [OP-07]

## [7.0.0] - 2026-08-06

### Changed

- **BREAKING — `design-prototype`'s publishing architecture was defective and is replaced.** This is
  a repair of a shipped architecture, not a local exception for one repository. The refresh template
  regenerated derived artifacts and then **committed and pushed them to the published branch**,
  while the skill instructed the operator to serve GitHub Pages from that same branch. One human
  push therefore produced **two** publications, and the skill asserted the opposite in its own
  words ("One round = one deploy"). The three loop guards the skill told operators to keep intact —
  `paths-ignore`, `[skip ci]`, `concurrency` — guard the refresh workflow against re-triggering
  *itself*; the template's own comment says so, and none of them reaches the Pages build. The
  template ships byte-for-byte into every generated prototype, so the defect was in the artifact the
  skill ships. Introduced in `bc1f901`. [OP-01]
- `templates/prototype-refresh.yml` is now one publishing chain in two jobs: check out → configure
  Pages → set up Node → `npm ci` → `node tools/refresh.js` → assemble the package →
  `actions/upload-pages-artifact` → `actions/deploy-pages`. It performs **no** `git commit` and
  **no** `git push`. [OP-01]
- **Permissions are reduced from repository write to the three a publishing job needs**:
  `contents: read`, `pages: write`, `id-token: write`, with `environment: github-pages`. The old
  `contents: write` existed only for the branch write that is gone. [OP-02]
- The published package is an **explicit include list**, not an exclude list — an exclude list
  silently ships the next directory someone adds. `.git`, `tools/`, `tools/node_modules` and
  `research/` are out by construction; `comments/` dumps are excluded deliberately because they
  carry names and email addresses. `fetch-depth: 0` stays, because `build-changelog.js` refuses a
  shallow history rather than publishing a truncated changelog that looks complete. [OP-02]
- The generated `.fig` now has a **stated delivery contract**: it is published inside the Pages
  package, so it has a stable URL beside the hub. An expiring workflow artifact was weighed and
  declined in the file — the retention window expires while the hub's link does not — and a second
  push is the defect itself. [OP-03]
- `concurrency` changes from `cancel-in-progress: true` to `false`. Cancelling a job whose output
  was a commit cost nothing; cancelling a deployment mid-publication leaves the live site half
  swapped. [OP-01]
- The fork / protected-branch condition is **removed rather than carried forward**, and the file
  says so. It existed only to avoid a red job where the token could not write; with no write there
  is no such failure mode. [OP-01]

### Added

- A migration route for prototypes already running the old template, in a new on-demand
  `references/design-prototype-publishing.md`. **This is the breaking part in practice:** migration
  is not a file swap. The operator must also change the repository's Pages source from
  branch-served to GitHub Actions, and a prototype that swaps the workflow while leaving
  `main / root` keeps publishing from the branch while the new workflow uploads an artifact nobody
  serves — a silent no-op that reads as a broken deploy. No file inside the prototype can carry that
  setting. [OP-05]
- `tests/test_prototype_refresh_workflow_contract.py` — the shipped template's **first** contract
  test. Nothing had ever parsed it. Every assertion is derived from the parsed YAML graph rather
  than from text: the permission resolver merges workflow- and job-level blocks and expands the
  write-all shorthand, so `contents: 'write'` cannot slip past a substring check; the self-push
  sweep reads every `run:` block in every step of every job; and the package check identifies the
  include list by its **shape** rather than by today's variable name. A companion test pairs the
  template against the skill's PHASE 9 text, so a round landing only one half cannot pass. [OP-04]
- `pyyaml` as a **test-only** dev extra. `project.dependencies` still has exactly one entry and
  `tests/test_dependency_contract.py` is unedited — that is the visible boundary marker. [OP-04]

## [6.1.0] - 2026-08-06

### Added

- An on-demand reference for `design-prototype`, `references/design-prototype-review-pages.md`,
  cited conditionally from PHASE 7, PHASE 11 and PHASE 12. Review-page and comment-loop
  documentation now lives off the mandatory invocation path, which took the `design` context family
  from **24 B** of headroom to 1,119 B without the ceiling moving. It also documents the
  inline-discussion module the previous round shipped undocumented — including why `data-c` must
  come from the data rather than from position, because every page carrying it is regenerated and a
  positional identity breaks silently. [IMPL-1]
- A third bucket in the repository language policy: reviewer-facing chrome — the settings panel, the
  sign-in surface, the review hub and the three review pages — is English regardless of the product
  language, guarded by a sweep over the shipped templates. The guard's stated limit travels with it:
  it proves "not translated into one of three named languages", not "is English". [IMPL-4]
- The end-to-end route from a Firebase comment dump to a closed finding, with the boundary — a dump
  is not a review and opens no case — stated in the same breath and guarded as a separate assertion,
  so a half-stated procedure fails. [IMPL-7]
- Entry-level discussion on the comment overview page, a third caller of the module the changelog and
  use-case pages already mount. [IMPL-3]
- A thumbnail affordance for use-case captures, keyboard-reachable and dismissible, absent entirely
  under `?nopanel=1`. [IMPL-5]
- Assertions for `loadDetail` and `resolveThread`, two shipped mechanisms that had a test each and no
  test that reddened when they were removed. Found by specifying revert probes for nine mechanisms
  and measuring two of them as green controls. [IMPL-2]
- A cross-origin assertion for `belongsToThisPage`, a fourth in-page consumer the previous round's
  enumeration missed. [IMPL-12]

### Changed

- **A re-measurement pass has one stated scope.** `impl-verify/SKILL.md` contradicted itself: one
  step said the mode re-measures the card's own DoD, the procedure it handed the reader to said
  every card. The expensive reading won, at a measured ten agents and 1,377,957 subagent tokens to
  close a guide in which six of seven cards were already `verified`. The selection rule now needs no
  state beyond the commit the verifying report already records, `not checked` is named as the
  abstention a non-re-measured card writes, and the **regression audit is explicitly not scoped** —
  guarded per file so the faster-and-blinder half cannot ship alone. `review-cycle/SKILL.md` carries
  the same scope so the loop does not re-derive it. [IMPL-8]
- **The demo panel navigates instead of re-rendering.** `sheetConfig`, `addContentSheet`,
  `renderChangelog` and `renderUsecases` are gone; `pageLinkConfig` normalises the same three config
  shapes into one button per configured review page, carrying the demo state across the hop. A
  prototype configuring the panel with `changelog: { src: 'changelog.json', … }` still works — the
  normaliser accepts the object form — but it now yields a link, not a drawer. `proto-tools.js`
  contains zero `global.fetch(` call sites, and that is the pinned invariant. [IMPL-6]
- Two guard constants assert their own membership in both directions. The skill tuple needed no
  length literal at all: which skills state the boundary sentence is re-derivable by sweeping the
  shipped `SKILL.md` files, and that is the form to copy. [IMPL-10]

### Fixed

- Two overclaiming comments in the overview tests: the `String()` coercion is total for the value
  space the Firestore SDK can return, not universally, and the collision test documents intended
  behaviour rather than guarding the coercion. [IMPL-11]
- The Surface-2 quoted-string extraction's measured limits are recorded where the derivation lives —
  quote-type-agnostic pairing, no JS-comment awareness, and the equality with a comment-stripped
  derivation measured rather than assumed. [IMPL-13]
- The overview page reads through `loadDetail` instead of borrowing `openThread` behind a
  `history.replaceState` stub and an in-flight counter that existed only to neutralise behaviour the
  new method does not have. [IMPL-3]

## [6.0.1] - 2026-08-05

### Removed

- The retired persisted review graph from the checkout: its 952-file
  `.review-lineage-archive/`, exported backlog, obsolete checkout attribute and empty runtime
  residue. The active Markdown-first workflow does not read this state; the predecessor remains
  recoverable from Git history.
- The archive-only configuration and test, plus stale pipeline notes that described deleted graph
  commands. `docs/pipeline-notes.md` remains the small on-demand overflow target for current work.

## [6.0.0] - 2026-08-05

### Changed

- **BREAKING — installing the toolkit now has a second step.** `references/finding_guard.py` reads
  Markdown with an implementation of CommonMark instead of a scanner of its own, so `markdown-it-py`
  is a runtime dependency with deliberately no fallback: two parsing paths would be two behaviours.
  "Clone and run `install.sh`" was a complete install through 5.x and no longer is. The guard exits
  on its first line with the install instruction, `install.sh` warns when the `python3` it finds
  cannot import it, and README documents it. Upgrading without installing the dependency leaves
  every lifecycle skill unable to run its lossless check.
- The guard's own rules about fence structure are gone. `_read_markdown` takes both the line array
  and the quoted set from the parser's token stream; `FENCE`, `_opens_fence`, `_is_closer`,
  `_fence_scan`, `_indent_width`, `CLOSER_INDENT_TOLERANCE` and `TAB_STOP` are deleted.
- `QUOTED_BLOCKS` includes `html_block`, so a lifecycle table inside an HTML comment, `<pre>`,
  `<script>`, `<style>` or `<textarea>` mints no identity — it closed cards from text no reader was
  shown. Measured over this repository: the open count did not move.
- `_visible_lines` takes content rather than a pre-split line list, so one line model exists. The
  previous signature rebuilt the retired model by rejoining with `"\n"`, which the documented-template
  Handoff gate depended on and which let five bullets joined by U+2028 read as five fields.
- `tools/probe_runner.py` refuses a run that never executed the suite — `baseline-uncollected:` and
  `probed-uncollected:` — so a non-measurement no longer reads as a `mismatch`.
- `check` refuses a partially reached corpus rather than reporting it on a passing line, and
  `--no-relative` closes the `diff.relative=true` route that emptied the changed set.

### Added

- `tests/test_foreign_repo_gate.py` — the first suite here that measures the toolkit against a
  repository that is not itself: derivation, a hidden lifecycle table, an accented (NFC) report
  filename, a dangling source ref, and a rewritten committed report.
- `tests/test_dependency_contract.py` — the dependency carries a ceiling (`>=3,<5`), the private
  markdown-it surface the guard reads is recorded and asserted both ways, and all three publishers of
  the install command must agree.
- A probe-concurrency rule where the probe contract lives, and a gate requiring the documented
  seven-column probe table.

### Fixed

- All three publishers of the install command name `python3 -m pip`, including the guard's own
  `ImportError` message — a bare `pip` may belong to a different interpreter than the `python3` every
  skill invokes.
- The `## Finding decisions` heading location, `_active_at_ref` under a wedged `git show`, the
  `IV-nn` downgrade rule, and the NFD reach guard, which previously fired only on macOS.

## [5.10.1] - 2026-08-04

### Added

- The adapter's ask branch now answers an off-scale reply. An operator answer that is not a value
  the chosen launch call's effort parameter accepts is not a resolution: it is recorded verbatim and
  named explicitly as off-scale, the effort half resolves to the strongest available option with the
  degradation stated, and the model half is resolved and named independently. No effort vocabulary
  was added — `references/runtime-execution.md:51` still carries no list on purpose.
- The named-model rule is enforced against report *content* for the first time.
  `NamedModelInReportsTests` reads what a committed implementation or verification report's
  `Reasoning tier applied` field actually says, deriving its subject set from the artifacts and its
  pre-rule exclusion from Git ancestry, and waiving the one already-committed defect through a
  self-invalidating exception.
- `review-cycle/SKILL.md`'s termination contract, no-auto-invoke boundary and operator-gate list are
  guarded; each of the three sections previously deleted with the suite fully green.
- Both delivery skills state the ordering that keeps a content-level gate honest: stage the round's
  own report, re-run the suite with it staged, then commit. Generalized in one line — any gate whose
  input includes the round's own artifacts is measured with those artifacts staged.

### Fixed

- A tier row is now one that *resolves a tier*, not one that says "effort". The keyword predicate was
  wrong in both directions: it read a summary bullet as a resolution (which reddened the suite) and
  let the exact target defect through when "effort" was changed to "setting". Three resolution
  shapes replace it, each anchored on a name or a coordinate word rather than on punctuation.
- A tier-row waiver must name exactly one row. Its `row` prefix was checked only with `startswith`
  against defective rows, so an empty prefix silently absorbed every defect in a file and reddened
  nothing. It is now asserted non-blank and unique across the report's whole field.
- The off-scale assertion pinned 437 of 470 added bytes verbatim. It now pins four short labels,
  each asserted unique in the file rather than merely present — 126 bytes.

## [5.10.0] - 2026-08-04

### Added

- `review-cycle`, the twentieth skill: it emits the review-to-delivery cycle as a plan and
  **invokes no skill itself**, which is what lets a cycle skill exist without falsifying "skills do
  not auto-invoke one another". Its substance is the termination contract, not the pipeline
  sequence — progress measured over the open **set** rather than the count, a stall condition, a
  hard round bound, and an optional severity floor. "Until zero" is unreachable by construction and
  the measured case is recorded as the reason: the 2140 round closed 13 cards while emitting 7 new
  findings [IMPL-1, IMPL-2, source operator-findings-20260804-0832 OP-01].
- `discharged` — the decision vocabulary's second word and the **only** exception to "a rejection
  closes only work no active guide plans". It is narrower than that rule, not weaker: the finding's
  substance must already be independently `verified` **and** one remaining card must be unable to
  reach `verified` at all. A mandatory sixth `Convergence evidence` cell names exactly two card
  refs and the checker re-derives every structural half from the graph, so a reader re-derives the
  closure instead of trusting it. First real use closed
  `…-2053.md#IV-01`, taking the open count from 8 to 7 [IMPL-3, source
  operator-findings-20260804-0832 OP-02].
- `tools/probe_runner.py` — a probe payload is now validated against the artifact **before** it is
  measured, refusing `target-missing`, `payload-absent`, `payload-ambiguous`, `payload-inert`,
  `predicted-test-unknown` and `undeclared-green-prediction`. Restore is from a **working-tree**
  snapshot rather than `HEAD`, verified byte-for-byte, and the reddened set is differenced against
  that command's own baseline. Its two rejection fixtures replay the 2140 round's two measured
  unexecutable specs. Results have a real home, `## Probe results`, in both delivery templates
  [IMPL-4, source operator-findings-20260803-2345 OP-01].
- Guards for four rules that shipped unguarded last round and could each be deleted at 279/279
  green: the launch-call enumeration itself (derived structurally, pinning no host-specific call
  name), the round-announcement obligation and its round-boundary reprint (one probe per half), the
  verification-report record **list item** rather than the already-guarded heading above it, and the
  failed-vs-impossible distinction [IMPL-5, IMPL-7, IMPL-8, sources …-0030.md IV-01, IV-03, IV-05].

### Changed

- The prior-failure escalation reason is scoped to the `high` row, where the ladder's step *is*
  within-row. Below `high` the ladder already carries a failed card to the next tier, so a failed
  `standard` card no longer has two different answers; the `economy` row is scoped identically and
  explicitly, rather than reproducing the finding one row down [IMPL-6, source …-0030.md IV-02].
- All five context-budget families re-measured live; four moved and were re-recorded once. **No
  ceiling was raised.** The `review` family is down to 316 B of headroom — un-breached, but below
  the "noise, not budget" line its own `headroom_rule` was written for; the re-flooring arithmetic
  is recorded as an option for the operator rather than applied [IMPL-9].
- `AGENTS.md` listed 19 skills while its own table listed 18 — `outcome-review` was missing from the
  previous round. Both corrected.

### Fixed

- `GHSA-rgw5-rvv9-x895` (high — `brace-expansion` DoS bypassing the CVE-2026-14257 mitigation): a
  newly published advisory against a transitive dev dependency, surfaced by running the Node block
  in full. `brace-expansion` 5.0.8 → 5.0.9 in `package-lock.json` alone. No policy exception was
  added — `npm-audit-policy.json` stays `"exceptions": []` — and the `uuid@^11.1.1` override was
  left intact, since `npm ls uuid` shows it still load-bearing.

## [5.9.0] - 2026-08-04

### Added

- Three invariants in `tests/test_lightweight_contract.py` that make the runtime adapter's tier
  rules falsifiable — **S** (symmetry: every runtime row resolves a model, an effort, and
  `per-agent`, derived structurally by iterating the rows `install.sh` implies rather than by a
  phrase list), **P** (provenance: the effort coordinate always ends with a named value and a named
  origin), and **C** (call selection: every sub-agent launch call is enumerated and the choice is
  itself a tier lever, asserted two-sided against the retired singular framing). All nine deletions
  the verifiers specified measured **0 of 232** reddened before this round; each now reddens at
  least one named test [Guide A IMPL-6, sources …-2106.md IV-01 and …-2104.md IV-02].
- A failure-escalation ladder in `references/runtime-execution.md`: a card that fails is
  re-attempted **one step up, once** — the next tier while one exists, and at the top the within-row
  alternative. An impossible card stays terminal and never escalates; the bound stops the rule
  becoming an unbounded retry [Guide A IMPL-4, source operator-findings-20260803-2125 OP-04].
- `**Reasoning tier applied:**` in `impl-verify`'s verification-report template, byte-identical to
  the label `start-impl`'s implementation-report template already uses, so the verification-tier
  floor is a single cross-artifact grep instead of prose self-assertion. The adapter's record
  heading was widened to cover both report kinds, so the citation resolves [Guide A IMPL-8, source
  …-2104.md IV-03].
- `test_the_effort_rule_has_exactly_one_home` — two-sided, file set derived from
  `tracked_markdown_records()` rather than a literal list [Guide A IMPL-5, source …-2104.md IV-01].
- A path check in `_parse_decisions`: a `## Finding decisions` section outside `docs/audits/` is now
  **refused**, naming the offending path. Measured before: the identical table under
  `docs/impl-guides/` closed its finding and `check` exited 0, byte-for-byte the same behaviour, so
  the location read as enforced and was not. Blast radius on the committed corpus is zero — exactly
  one artifact carries the section and it was already in the right place [Guide B IMPL-1, source
  …-2053.md IV-01].

### Changed

- The orchestrator's own effort is stated as a **live** value — the one the session is actually
  running at. `~/.claude/settings.json` is named as an inadmissible source, with the measured case:
  it read `high` while the session ran at `max`, so every tier claim in that round's report was
  wrong by a notch and the error was invisible because the report was internally consistent
  [Guide A IMPL-1, source OP-01].
- `Workflow` is named alongside `Agent` in Step 1 with their real parameter sets — `Agent` carries
  per-agent `model` and workspace isolation but **no** `effort`; `Workflow` carries both, gated on a
  per-turn user opt-in. Choosing the weaker call silently drops a coordinate from every tier in the
  round, which every round to date did, honestly reported and never fixed, because the alternative
  was never named [Guide A IMPL-2, source OP-02].
- An effort the chosen call cannot carry stays missing and is **recorded**; it never licenses
  substituting a different model to restore an on-table pair. The two passages that permitted the
  misreading sat 45 lines apart and the reader met the wrong one first [Guide A IMPL-3, source OP-03].
- The within-row escalation-reason list narrowed from four reasons to two, operator-directed: a
  prior attempt at this tier that produced a `failed` outcome, or genuinely architectural work. The
  previous four fired on nearly every card in a review-driven toolkit — this round's own
  orchestrator read them as satisfied for four of nine agent calls before the operator stopped it. A
  named reason that almost always matches is not a filter. The table's combinations and prices are
  unchanged.
- `start-impl` now states its own resolved model and effort plus a scoped citation instead of
  restating three adapter rules in full. The copies had already diverged — the adapter exempts a
  single-tier round, `start-impl`'s copy did not [Guide A IMPL-5].
- `start-impl` announces a round's place in the whole plan **before launching** — cards done of
  total, round N of M, and this round's agents with their card IDs — and prints the progress line at
  every round boundary, not only after a card closes. Operator-directed: a round can run for tens of
  minutes behind one agent, and without this an operator cannot tell a working round from a stuck one.
- `Confirmed by` names the operator; the **conversation is the containing minute-stamped decision
  report**, unique per round and immutable. The cell was the wrong place to ask: no production row
  satisfied the old rule, including the contract's own example. The blanket "the checker enforces
  every rule above" claim is replaced by an accurate split naming both sides, and the cell carries
  the same explicit carve-out `Revisit when` already had [Guide B IMPL-2, source …-2053.md IV-02].
- `test_the_adapter_states_the_verification_tier_floor` normalizes whitespace before matching, so it
  pins the rule rather than its physical line break; the in-band "keep the sentence unbroken"
  instruction it forced onto the delivery family's mandatory path is gone [Guide A IMPL-7, source
  …-2106.md IV-02].
- `context-budget.json` re-recorded after every `SKILL.md` edit landed. Four families moved;
  `delivery` moved most (65,983 → 70,633 B) and its ceiling was re-floored to 78,000 B under the
  fixture's own `headroom_rule`, because 367 B of headroom is noise, not budget [Guide A IMPL-9].

### Fixed

- `IV-04` is bound to the verification that discharged it. Its remediation shipped at `cbe1808` —
  three verification reports, eight cards, one `verified` row each — but no card cited it, so the
  graph had no path from the finding to its own closure [Guide B IMPL-3, source …-1721.md IV-04].

## [5.8.0] - 2026-08-03

### Added

- `outcome-review` — the toolkit's 19th skill. Takes two explicit paths (a source report and the
  report that closed its findings) and re-reads each closed finding's expected effect against the
  current artifact, reporting three detection classes: effect not achieved, closed correctly with
  the observable unchanged, and the finding itself defective (no admissible expected effect). Each
  class is pinned to a measured case from this round (`CR-38`/`IMPL-20`, `OP-03`/`IMPL-26`,
  `CR-39`/`IMPL-14`) rather than an invented example. It closes nothing, reopens nothing, and never
  mutates a prior outcome — a result travels forward as a new `EFF-nn` row, the same mechanic the
  `IV-nn` downgrade rule already uses [IMPL-5, source operator-findings-20260803-1724 OP-01].
- `## Expected effects` — a four-cell table (`Finding | Observable | Read how | Value at emission`)
  in `references/review-lifecycle.md`, alongside `## Finding decisions`. Every report emitting
  `## Findings` now carries one row here per emitted row; a missing section or an unrowed finding is
  a defect of the report. The admissibility rubric names the failure mode verbatim — `"the code is
  correct"`, `"the issue is fixed"`, and any restatement of the recommendation are inadmissible, since
  none names an observable — and defines the revert-probe form for existence-shaped observables
  (`Observable:` the named test, `Read how:` revert and confirm it fails, `Value at emission:` no
  such test exists). An inadmissible or absent expected effect is a defect of the finding, not of the
  implementation that addressed it [IMPL-1, source operator-findings-20260803-1724 OP-01].
- `references/finding_guard.py` parses `## Expected effects` and gained the `EFF` finding prefix. It
  enforces an exact `path#ID` first cell resolving to a finding in the same report, four non-empty
  cells, no duplicate subject, and completeness against that report's own `## Findings` rows —
  entirely opt-in on the section's presence, so every report committed before this obligation stays
  unaffected by `check --base HEAD` [IMPL-2, source operator-findings-20260803-1724 OP-01].
- Two sweeps in `tests/test_skill_behaviour.py`: every `SKILL.md` documenting a `## Findings` heading
  must also document `## Expected effects`, with the skill list derived from disk so a skill added
  later is covered the moment it exists; and `outcome-review`'s three detection classes plus their
  three measured case identifiers are pinned, so an ordinary editorial pass cannot quietly trim the
  substance that keeps the skill a measurement rather than a ritual. Both are settled with a revert
  probe against a real file [IMPL-7, source operator-findings-20260803-1724 OP-01].

### Changed

- Eight report templates — `extended-code-review`, `redo-code-review`, `latest-changes-review`,
  `impl-verify`, `ux-review`, `product-review`, `conversion-review`, `legal-review` — gained the
  `## Expected effects` section immediately after `## Findings`, one identical insert citing
  `references/review-lifecycle.md` rather than restating its rubric
  [IMPL-3, source operator-findings-20260803-1724 OP-01].
- `vault-review/SKILL.md` gained the same section while staying inside the 30,000 B target: the
  now-redundant `TIPS FOR THE REVIEWER` section (already covered by shared references and the area
  checklist) was removed, a net change of 29,979 B → 29,554 B
  [IMPL-4, source operator-findings-20260803-1724 OP-01].
- `outcome-review` registered in the `delivery` family (`tests/fixtures/skill-behaviour/families.json`
  and its evidence set) with a direct and a `paraphrase: true` routing brief added to
  `routing-briefs.json`, measured against every existing brief so no sibling skill starts
  false-claiming it [IMPL-6, source operator-findings-20260803-1724 OP-01].
- `CLAUDE.md`, `AGENTS.md`, `README.md` — skill count 18 → 19; `CLAUDE.md`'s skill map gained the
  `outcome-review` row and `## Lifecycle` gained the expected-effect sentence
  [IMPL-8, source operator-findings-20260803-1724 OP-01].
- `tests/fixtures/skill-behaviour/context-budget.json` re-recorded once, after every `SKILL.md` edit
  in this round had landed. Four families moved — `review` +2,560 B, `delivery` +2,183 B,
  `experience` +2,564 B, `memory` +1,758 B net — all via `references/review-lifecycle.md`'s new
  section (+2,183 B) reaching them on the mandatory path, three combined with their own maximum
  skill's own template insert. `design` is unmoved: `design-prototype` never cites
  `review-lifecycle.md` on its mandatory path. No family breached its ceiling; none was raised
  [IMPL-9].

## [5.7.1] - 2026-08-03

### Added

- In-process CLI harness in `tests/test_finding_guard.py` — `run_guard_in_process` drives `main()`
  under a patched `subprocess.run` so an exit code enters the test contract, with `wedged_git`
  timing out only named git subcommands. `run_guard` shells out and can never see such a patch, so
  both shapes stay [IMPL-2, IMPL-3, source verify-report-20260803-1721 IV-02, IV-03].
- An explicit positive-direction test for the frontmatter-boundary rule: a note carrying `outcome:`
  inside its frontmatter is asserted to carry it there *and* to draw no linter output, instead of
  the direction being inherited from a general "this valid note passes" assertion
  [IMPL-1, source verify-report-20260803-1721 IV-01].

### Fixed

- The frontmatter-boundary regression guard was vacuous. Its fixture's body line was a Markdown
  list item, which the anchored `^outcome: (done|partial|abandoned)$` pattern matched in neither the
  pre-fix whole-file grep nor the post-fix frontmatter-scoped one, so the note failed in both worlds
  and reverting `doctor.sh` left the suite green. The body line is now a column-0 `outcome: done`;
  the revert probe reddens exactly two tests. `brain-memory/setup/doctor.sh` is unchanged — the
  production behaviour was already correct [IMPL-1, source code-review-report-v10 CR-33 and
  verify-report-20260803-1721 IV-01].
- A wedged git no longer passes a bare `finding_guard.py check`. `_default_base` collapsed a `_git`
  timeout string into the same `None` it returns for "not a Git work tree", so the run printed
  `warning: no Git HEAD to compare with` and exited 0 with the immutability and Handoff guards
  silently skipped. It now returns `(base, errors)` and `main` prints
  `ERROR: git rev-parse timed out (60s)` and exits 1. Both `_git` call sites are covered; a genuinely
  absent HEAD still warns and exits 0 [IMPL-2, source verify-report-20260803-1721 IV-02].
- `test_handles_git_subprocess_timeout` asserted only `"timed out"`, so the message could lose the
  subcommand name — the entire reason a timeout travels as a string rather than being raised — and
  stay green. It now asserts `git diff timed out`, and the exit code is asserted at the CLI level
  for both invocation shapes [IMPL-3, source verify-report-20260803-1721 IV-03].

## [5.7.0] - 2026-08-03

### Added

- `## Finding decisions` — a finding the operator decided against is closed by an attributed row,
  the first and only closure outside an independent `verified` outcome. Five mandatory cells, an
  exact `path#ID` ref, `rejected` as the whole vocabulary, and refusals for a bare ID, an empty
  field, a duplicate, a dangling ref, or a decision on work a live guide already plans
  [IMPL-33, source operator-findings-20260803-1454 OP-01].
- `references/severity-mapping.md` — what a `critical`/`medium`/`low` filter means against each
  review skill's own emitted vocabulary, including stated rules for legal-review's two exposure
  tiers and conversion-review's expected-value ranking, which have no clean three-way split
  [IMPL-23, source CR-36].
- `tools/skill_payload_budget.py` carries `TARGET_EXEMPTIONS`: one reviewed, dated, measured
  waiver for `design-prototype`. It never lifts the hard cap, and a stale entry fails the tool
  [IMPL-26, source operator-findings-20260803-1424 OP-03].
- `tests/support.py` — one home for `load_guard`, the single helper that met the Rule of Three
  [IMPL-27, source CR-42].
- Paraphrase routing briefs, one per family, with two honest `known_limit` records for the
  families whose descriptions do not survive a paraphrase, and a written escalation trigger for
  when a token-overlap matcher stops being sufficient evidence [IMPL-20, source CR-38].
- The quality-gate command block is now machine-checked across its four copies — the invariant
  IMPL-22 propagated by hand and which no test actually covered.

### Changed

- A tier resolves to a model **and** an effort, both per card, and the rule now has one statement
  and two citations across planner, adapter and executor: the planner composes rounds tier-first
  and forbids a bare tier range, the adapter resolves a knowingly-kept mixed bundle, the executor
  records the uplift instead of taking `max()` for free. Runtime detection enumerates every
  sub-agent launch call, because the choice of call is itself a tier lever
  [IMPL-25, IMPL-28, IMPL-29, IMPL-30, IMPL-32].
- The verification-tier floor moved into the adapter its citation had been pointing at
  [IMPL-31, source operator-findings-20260803-1435 OP-02].
- Python coverage is measured by branch, with floors re-measured on the integrated tree: 82% for
  `references/finding_guard.py`, 47% for `tools/` [IMPL-22, source operator-findings-20260803-1424
  OP-04].
- The Node coverage inventory is rooted at `design-prototype/` instead of `design-prototype/tools/`,
  so `templates/*.js` can no longer escape the ratchet [IMPL-19, source IV-03].
- `mypy` runs with `strict = true`; `tests/` stays out of `files` on a measured decision (66 errors)
  [IMPL-17, source CR-34]. Python dev tools are exact-pinned [IMPL-12, source CR-45].
- All 18 skills name their version-display target, and the guard is derived from the citation, so a
  skill added later is covered the moment it exists [IMPL-24, sources IV-01 and CR-06].
- `impl-guide` proposes rejections and never writes one itself; an unconfirmed rejection stays open
  [IMPL-34, source operator-findings-20260803-1454 OP-01].

### Fixed

- `finding_guard.py` names the file when an artifact cannot be decoded, and bounds its git
  subprocess calls at 60 s through the same error channel [IMPL-1, IMPL-2, sources CR-25, CR-26].
- A bare `IMPL-nn` row no longer licenses downgrades spanning two guides, where card IDs collide
  [IMPL-16, source CR-32].
- `uninstall.sh` can clean a moved repository instead of reporting `0 skill(s) unlinked`; a foreign
  resolving link is still never touched [IMPL-21, source operator-findings-20260803-1424 OP-01].
- `doctor.sh` checks required fields against the frontmatter block, not the whole note, so a body
  line can no longer produce a false PASS [IMPL-6, source CR-33]; `$bin` is quoted in the Codex MCP
  probe [IMPL-5, source CR-29].
- `quality/*.js` is inside the shipped npm lint and format gates [IMPL-9, source IV-02]; the Node
  test-count floor is ratcheted to the real count [IMPL-10, source IV-04].
- `ruff`'s exclusions are anchored to the repository root [IMPL-11, source IV-05]. Note the form:
  `"./docs"` anchors, `"/docs"` matches nothing and silently un-excludes the immutable corpus.
- Polish maintainer comments and reference prose translated, with every user-facing Polish string
  left byte-identical [IMPL-7, source CR-37]; dead `MCP_REMOTE_SCRIPT` retired [IMPL-8, source
  CR-44]; `Bash(git push*)` removed from the standing allowlist [IMPL-18, source CR-28]; one CI run
  per ref [IMPL-13, source CR-31].

### Rejected

- `CR-27`, `CR-30`, `CR-35`, `CR-41` and `CR-43` are closed as operator-confirmed rejections, each
  with its reason and the fact that reopens it, in
  `docs/audits/operator-decisions-20260803-1512.md` [IMPL-35]. Open findings: 40 → 35.

## [5.6.0] - 2026-08-03

### Added

- Python coverage measurement in CI: the unittest step runs under `coverage`, with recorded floors
  of 85% for `references/finding_guard.py` and 54% for `tools/` [IMPL-15, source CR-17].
- Full-inventory Node coverage ratchet: the checker derives the executable inventory from disk and
  fails `INVENTORY_UNFLOORED` when any non-test `.js` lacks a baseline entry; refresh.js gained a
  seam test and every report file a measured floor [IMPL-14, source CR-16].
- Contract tests for the mutating setup paths (fresh/marked/foreign/inconsistent fixture homes:
  idempotence, backups, refusals, marker-merge preservation) and for install.sh recovery
  [IMPL-17, IMPL-18, sources CR-18, CR-21].
- `tests/test_version_consistency.py`: version.txt, the newest CHANGELOG entry, and CLAUDE.md must
  agree, and AGENTS.md may carry no literal semver [IMPL-4, source CR-07].
- An executable verification path for the `.fig` export: a 417-byte synthetic schema-only donor
  (base64 text fixture, regenerable from a committed `.kiwi` source) drives a generate-fig →
  decode/inspect round-trip test; the real-Figma import hop is documented as a manual acceptance
  step [IMPL-20, source CR-23].
- A canonical review-cluster split (1-4 / 5-8 / 9-13 / 14-17 / 18-24) lives once in
  `references/review-areas.md`, cited by the three review skills and pinned by a tiling test that
  restores area 24 to redo and latest-changes flows [IMPL-5, source CR-09].
- Polish routing triggers for six skills and an all-skills false-positive sweep with per-brief
  named allowances; every family now carries a Polish brief [IMPL-13, source CR-12].
- Release tagging: both bump procedures now create `git tag v{version}` after the bump commit,
  `v5.5.1` was tagged retroactively at its bump commit, the 59 stale `impl-save/*` tags were
  swept with per-tag classification evidence, and the merge procedure blesses a start-of-round
  sweep of leftovers [IMPL-10, source CR-08].

### Changed

- One home per duplicated rule: the 12 inline version-display paraphrases (with their off-by-one
  path) are replaced by citations of `references/version-display.md` with per-skill display
  targets, and open-threads now displays the toolkit version too [IMPL-3, source CR-06].
- Entry-point docs stopped duplicating facts: AGENTS.md points at version.txt instead of a
  hardcoded number, and all three quality-gate lists match what CI actually runs
  [IMPL-4, source CR-07].
- The untrusted-content boundary is cited by its two highest-exposure readers (vault-review
  PREPARATION, brain-memory RECALL) and conditionally by open-threads for foreign repositories
  [IMPL-11, source CR-10].
- The Polish output profile is wired into brain-memory SAVE, session-wrap-up Phase 3c, and
  goal-loop's condition template, whose prose tokens are now idiomatic Polish
  [IMPL-12, source CR-11].
- The context-budget classifier strips emphasis before sentence-splitting and counts imperative
  reads, so bold sentence boundaries can no longer hide mandatory references; family figures were
  re-recorded honestly (latest-changes-review 20,828 → 34,537 B) [IMPL-9, source CR-05].
- Sync-coupled sibling logic has one definition point: `brain-memory/setup/lib.sh` (endpoint
  constants, config predicates, XDG resolution, jq handler filters) sourced by setup/doctor/
  uninstall, and `quality/evidence-utils.js` for the duplicated digest/path helpers — proven
  behavior-preserving by a 60-invocation byte-identical doctor probe [IMPL-21, source CR-24].
- The `high` reasoning tier is calibrated Opus 5-first; Fable 5 requires a named, recorded
  escalation reason, and a runtime exposing only a model selector collapses each combination to
  its cheaper first-listed model [operator decision during this round].
- `ruff format` no longer covers the immutable `docs/` and `.review-lineage-archive/` trees,
  removing the latent gate deadlock with the immutability guard [IMPL-1, source CR-14].
- `HAND-nn` handoff-gap identities are explicitly documented as outside the automated no-loss
  guarantee, with a named escalation trigger [IMPL-8, source CR-13].

### Fixed

- Committed file→symlink typechanges no longer bypass the immutability guard (`AMDRT`), and
  symlinked artifacts are rejected at discovery [IMPL-6, source CR-04].
- `finding_guard` fails fast on a nonexistent or file `--root` instead of printing a hollow `ok`
  [IMPL-7, source CR-20].
- A fully successful claude-only `setup.sh --apply` exits 0 [IMPL-16, source CR-19].
- Rerunning `./install.sh` after moving the repository actually recovers: dangling symlinks are
  replaced regardless of ownership prefix; foreign links that resolve stay refused
  [IMPL-18, source CR-21].
- `render.js` resolves the images symlink target absolutely, so the documented relative-directory
  invocation no longer produces broken images [IMPL-19, source CR-22].
- The dead Python-coverage checker cluster (146-line script, `terminal_python` baseline section,
  orphaned fixtures) is deleted [IMPL-2, source CR-15].

## [5.5.1] - 2026-08-03

### Changed

- `firebase-admin` bumped to `^14.2.0` with an `overrides: {uuid: "^11.1.1"}` — the bump alone did
  not clear advisory 1119441 because Google's transitive deps still resolve an old `uuid`; the
  override closes it at the source. `npm audit` is fully clean (0 vulnerabilities) and the
  audit-policy exception list is empty again; all 69 Node tests, coverage ratchet, formatter, and
  linter pass against the new majors [owner decision, closes the 1119441 exception early].
- The advisory calibration table gained a within-row tiebreaker: the first-listed model×effort
  combination is the default; the alternative requires a named, recorded reason (latency/base-model
  judgment for `Opus 5 medium`, cost near the economy boundary for `Luna xhigh`).

## [5.5.0] - 2026-08-03

### Added

- `check` reports the derived open count on its success line (`ok (N findings, M cards, K open)`),
  so every artifact save and CI run surfaces open work without a separate checkpoint [IMPL-1,
  source OP-01].
- A third card reasoning tier `economy` for well-specified, tightly scoped work whose guide and
  independent verification carry the quality burden, plus a dated advisory calibration table in
  `references/runtime-execution.md` mapping tiers to model×effort combinations for the Claude
  family (Fable 5 / Opus 5 / Sonnet 5 / Haiku 4.5 — Haiku takes no `effort` parameter) and the
  GPT-5.6 family (Sol / Luna at `none..max` efforts; Terra deliberately skipped — Luna and Sol
  dominate it on the Pareto frontier). The runtime's enumerated values always win; degradations
  are recorded. `impl-guide`, `start-impl`, and `impl-verify` speak the three-tier vocabulary;
  verification never runs below the implementing tier [IMPL-2, IMPL-3, source OP-02].

## [5.4.1] - 2026-08-03

### Fixed

- The immutability guard enumerates both ends of committed renames (`--no-renames`): a committed
  `git mv` of a committed lifecycle artifact no longer bypasses `check` [IMPL-1, source CR-01].
- Fenced code blocks no longer parse as lifecycle state: a quoted `## Card verification`,
  `## Findings`, or `## Handoff` inside ``` / ~~~ fences creates no identity, closes nothing, and
  activates nothing; a fence opener is the marker plus at most one info token, so wrapped prose
  starting with backticks does not open a fence [IMPL-2, source CR-02].
- npm-audit policy carries one reviewed, expiring exception for advisory 1119441 (`uuid` <11.1.1,
  transitive via the deliberately pinned `firebase-admin@13`), unblocking the CI audit gate; the
  policy CLI tests now run against a temp empty-policy fixture instead of the live policy file, so
  a legitimate exception no longer reddens the suite [IMPL-3, source CR-03].

## [5.4.0] - 2026-08-03

### Added

- `session-wrap-up` derives the open review set before closing a session: in a repository carrying
  lifecycle artifacts it runs `finding_guard.py open --root .` and records the open count plus every
  exact `path#ID` ref in the wrap-up summary and saved session context, pointing to `/open-threads`
  when non-zero [IMPL-1, source OP-01].
- `open-threads` sweeps unmerged branches: a read-only enumeration of local branches not merged into
  the checked-out commit whose commits touch `docs/audits/` or `docs/impl-guides/`, rendered as a
  visibility-only `## Unmerged lifecycle branches` section in the snapshot [IMPL-2, source OP-02].

## [5.3.2] - 2026-08-03

### Fixed

- Downgrade coverage now comes only from identity-creating finding rows: `_parse_findings` collects
  mentions solely from rows whose first cell is a valid finding ID (any column of those rows), so a
  prose-only mention inside `## Findings` no longer lifts the downgrade guard while creating no
  `IV-nn` identity. Contract docs state the row-only rule [IMPL-1, source IV-01].

## [5.3.1] - 2026-08-03

### Fixed

- `_silent_downgrades` now checks coverage per card: a report that downgrades a committed-`verified`
  card must name that card inside its `## Findings` section (exact `path#IMPL-nn` ref or bare ID) —
  previously any finding row of any kind lifted the guard, so downgrading two cards while naming one
  closed the second regression silently. Mentions outside `## Findings` do not count; `not checked`
  remains exempt. `references/review-lifecycle.md` and CLAUDE.md state the per-card rule [IMPL-1].

## [5.3.0] - 2026-08-02

### Added

- `references/runtime-execution.md` — the on-demand runtime adapter. Cards now state a neutral
  reasoning tier and an explicit capability requirement instead of a vendor model name, and
  `start-impl` maps that tier against what the active runtime actually exposes. The
  shared-directory path (disjoint file ownership, orchestrator-only commits, serial integration)
  is first-class, not a degraded fallback, and an agent is never told it has isolation the runtime
  does not provide [IMPL-1].
- A mandatory HEAD precondition: every agent reports the commit it started from and the
  orchestrator compares it with the expected base before work begins. The previous round lost time
  to worktrees silently provisioned at `8c86eae`, a commit predating this pipeline [IMPL-1].
- `tests/test_skill_behaviour.py` — a small behavioural evaluation tier measuring routing
  (omission and false claims over a fixture of task briefs), required evidence (report templates
  parsed and fed through the guard), per-invocation context cost against per-family ceilings, and
  finding survival across a real six-file lifecycle chain. It cannot judge whether a review finds
  the right defects; that needs a model in the loop, and the module says so [IMPL-3].
- `tests/test_brain_memory_contract.py` and a fixture vault covering a historical v2 note, a valid
  post-cutover v3 note, and five distinct invalid post-cutover notes [IMPL-4].
- A contract test that materializes the documented report templates and runs them through
  `finding_guard.analyze()`, so a template can no longer drift away from the parser silently
  [IMPL-8].

### Changed

- `brain-memory/setup/doctor.sh` negotiates the session contract from the vault's
  `AI/Sessions/__manifest.md` instead of hardcoding a version: it reads the declared contract and
  cutover, validates new notes against them, never fails pre-cutover notes, and warns and skips
  when the vault declares a contract this repository does not implement. v3 frontmatter, the
  mandatory `## Routing pamięci` table, `## Stan wykonania i provenance`, `## Co powstało`, and the
  manifest's `record_type`/`delivery_state` pairing are enforced for post-cutover notes [IMPL-4].
- Guides, implementation reports, and verification reports are minute-stamped, and each names its
  exact predecessor in `Source:`. A retry is a new linked file, never an edit of a committed one —
  the deadlock fixed for `open-threads` in 5.2.0 was a workflow-wide naming class [IMPL-2].
- `partial` joins `failed` and `blocked` as a downgrade that must carry an `IV-nn` row. An
  independent verifier stating a DoD is unmet is the same contradiction as a failure, and it
  previously vanished into the unordered union. `not checked` is deliberately excluded: abstaining
  from a check contradicts nothing [IMPL-5].
- `impl-verify`'s per-card heading is colon-free, so it is no longer parsed as a card definition.
  A verification report written to the documented template now passes the check that same skill
  mandates; the template's Handoff Scope line was wrapping card refs and IV IDs in one backtick
  pair, which matched no ref pattern at all [IMPL-8].
- `ux-review` and `legal-review` instruct marking a preserved ID as persisting, so the
  consumer-side rule added in 5.2.0 has something to trigger on [IMPL-7].

### Fixed

- The `-z` flag on the `git diff` side of the change scan now has a regression test. Removing it
  previously left the whole suite green while `guard_changes` silently returned no errors for a
  rewritten committed artifact at a non-ASCII path [IMPL-6].

## [5.2.0] - 2026-08-02

### Added

- The lossless check rejects a verification report that downgrades a card an unchanged committed
  report marked `verified` unless it emits at least one `IV-nn` finding, so a regression found in a
  later round reopens as tracked work instead of disappearing into an unordered outcome union
  [IMPL-1].
- Test coverage for `## Finding projection` parsing — duplicate and dangling projection refs — and
  for the `unplanned` and `not attempted` open states [IMPL-7].

### Changed

- `check` defaults `--base` to `HEAD` inside a Git work tree, so a bare run no longer skips the
  immutability and Handoff guards and prints a hollow `ok`; outside a work tree it warns on stderr
  and exits 0. `open` still takes no default base and stays a pure derivation [IMPL-4].
- Open-thread snapshots are minute-stamped (`open-threads-YYYYMMDD-HHMM.md`), so a second run on the
  same day no longer rewrites a committed artifact and deadlocks against the immutability guard
  [IMPL-3].
- A card addressing a persisting finding must cite every still-open recurrence as an additional
  `**Source:**` ref, so older identities stop accumulating as `unplanned` duplicates per re-audit
  round [IMPL-6].

### Fixed

- Git status and diff paths are read as `-z` NUL records, so renames and paths containing spaces or
  non-ASCII characters are guarded instead of silently missing every lookup. A `git mv` of a
  committed lifecycle artifact previously exited 0 with `ok` [IMPL-5].
- CI computes the guard base from `github.event.before` on push events under a full-depth checkout,
  so a multi-commit push is guarded across its whole range rather than only its last commit; branch
  creation and force pushes fall back to `HEAD^` [IMPL-2].

## [5.1.0] - 2026-08-02

### Added

- Added a dependency-free lossless finding check that derives the lifecycle graph from Markdown in
  memory and rejects incomplete scope, duplicate IDs, dangling references, missing verification
  rows, and mutation or deletion of committed lifecycle artifacts.
- Added compact card-result and card-verification tables, plus presentation-only finding projections.

### Changed

- Quick reviews now persist actionable `LCR-nn` findings while clean results remain chat-only.
- Conversation and legacy inputs are imported into small `OP-nn` source reports before planning.
- Every workflow producer runs the same check; `open-threads` consumes its complete derived open set.
- New lifecycle artifacts are committed after validation without staging unrelated work.

## [5.0.0] - 2026-08-02

### Changed

- Replaced the executable review-lineage graph with one Markdown lifecycle contract based on exact
  report paths, stable finding/card IDs, Git commits, and a compact handoff block.
- Restored the review → plan → implementation → verification skills to their pre-graph procedures,
  then retained only the lightweight text handoff needed between them.
- Reduced conversion, UX, legal, merge, and open-thread skill bodies; detailed area checklists load
  on demand.
- Simplified the skill byte gate to raw invocation bytes: 30 KB target, 50 KB hard cap, no waivers.
- Replaced graph-specific CI and tests with active-skill integrity, reference, size, memory, and
  design-prototype gates.

### Removed

- The active `lineage/` runtime, sidecar commands, ingress/settlement contracts, start-impl graph
  orchestration utilities, terminal-continuation requirement, fixtures, and graph-specific tests.

### Preserved

- The current `design-prototype` feature set, templates, import/export tools, stakeholder-comment
  loop, Node tests, coverage, lint, formatting, and dependency-audit policy.
- The pre-graph portable `brain-memory` bootstrap and conscious V2 session-memory behavior.
- `.review-lineage-archive/20260731-v4/` as inert, Git-tracked recovery history; active skills and
  CI never read it.

## [4.1.0] - 2026-07-31

Lineage diet Step 5 (docs/impl-guides/lineage-diet-plan-20260731.md): the
verification run. One real review → impl-guide → start-impl → impl-verify cycle
on this repository against the lean root, measured against the plan's baseline
table. **Per-cycle lineage overhead is 19.4% of baseline** (2,463 B/event
against 12,685 B/event), meeting the ≤ 20% DoD, and all three protected
invariants were forced once each in the live run. Full numbers in
[docs/impl-guides/lineage-diet-step5-measurements-20260731.md](docs/impl-guides/lineage-diet-step5-measurements-20260731.md).

The cycle failed twice on the pipeline's own documented routes, which is what it
was run to find out. Both are recorded as cases on the now-initialized graph.

### Fixed

- **The review ingress no longer refuses itself.** `references/review-ingress.md`
  tells every review producer to stage its request under
  `.review-lineage/pending/` and then run `ingest-review`; nothing ignored that
  directory after the Step 2 cutover deleted the 555 files it used to track, so
  the staging step made the tree dirty and the next line of the same recipe
  refused it with `GIT_TREE_DIRTY:1`, exit 11. One `.gitignore` rule fixes all
  four recipes that stage there (`case_9e12a41ba2267f5108723c20`,
  `verified_resolved`).
- **`OSError` is inside the CLI status contract.** `lineage/cli.py`'s `main()`
  mapped five exception families onto `EXIT_BY_STATUS` and `OSError` was not one
  of them, so `run_gc` — which unlinks staging files outside a `try` — escaped as
  a traceback with nothing on stdout and exit `1`, a code the contract does not
  define. `main()` now emits `{"status": "unavailable"}` with a named
  `HOST_IO_UNAVAILABLE:<type>:<name>` reason and exit `12`, at the one seam every
  handler returns through rather than at the single handler where it was
  observed (`case_2ac682b7662ff5255ffe70a0`, `verified_resolved`).

### Added

- `tests/test_lineage_lean_invariants.py::StagingDirectoryDoesNotDirtyTheTreeTests`
  — asserts the property the ingress depends on (staging leaves `git status`
  silent) plus the containment direction (the rule must not reach
  `.review-lineage/v4/events/`, which is history).
- `tests/test_lineage_v4_cli_flags.py::HostIoStaysInsideTheStatusContractTests`
  — the reproduction asserting status **and** exit code, the reason format, a
  source-derived guard that no `main()` return escapes `EXIT_BY_STATUS`, and a
  clause-ordering pin. Both new groups were mutation-checked: break the subject,
  confirm the failure, restore.
- `docs/audits/code-review-report-v8.md` (areas 3 and 7), the guide, the
  implementation report and the verification report the cycle produced — the
  first artifacts on the fresh lean root.

### Changed

- `CLAUDE.md`'s Known Issues re-derived against the initialized graph: **11
  cases, 9 open, 2 `verified_resolved`**. Two of the nine block a documented
  route — `start-impl/SKILL.md` still names `start-impl/tools/attempt_dispatch.py`
  as the only way to open an attempt, which Step 2 deleted, and nothing states
  that a guide must carry its *source's* ref set rather than the checkout's.
- Two gotchas extended and their detail moved to `docs/pipeline-notes.md` to stay
  under CLAUDE.md's 40,000-byte cap: the deletion-shaped sibling of "a fix that
  names its sites will be incomplete", and the wrong-target mutation probe (a
  first-occurrence `str.replace` mutates the wrong copy and reports green).

## [4.0.0] - 2026-07-31

Lineage diet Step 4 (docs/impl-guides/lineage-diet-plan-20260731.md): prose
deduplication. Four near-identical ingress recipes, two near-identical
`--active-backlog` procedures and one 868-byte terminal paragraph repeated in
every skill collapse into shared references; three conditional modes move out of
the skills that only sometimes run them. **66,081 bytes leave the SKILL.md mass**
(551,483 → 485,402, −12.0%). Section names move under their callers, so the
major version.

### Added

- `references/review-ingress.md` (10,235 B) — the one finalized-report →
  detached-receipt recipe. `extended-code-review`, `redo-code-review`,
  `product-review`, `ux-review` and `conversion-review` run it end to end and
  keep only their producer literal, producer-key shape, normalized projection,
  report path and evidence boundary.
- `references/active-backlog-companion.md` (2,779 B) — the `--active-backlog`
  post-ingress companion, parameterized by `{producer}`, replacing one copy in
  each code-review entry point.
- `references/impl-guide-active-backlog.md` (10,605 B) — read only for
  `/impl-guide --active-backlog`: re-derivation, coverage index, the five
  dispositions, partitioning, honest partial-progress registration.
- `references/impl-guide-proposal.md` (5,159 B) — read only when the operator
  states the work instead of naming a report.
- `references/conversion-review-modes.md` (9,576 B) — `PROTOTYPE MODE` and
  `DELTA MODE`, read only when their condition holds.
- `references/terminal-continuation.md` gains `## Invocation procedure`; the
  marker becomes a pointer to it.
- `references/post-report-apply.md` gains the scope guard and the
  "a re-review never closes anything" rule that five skills each carried.

### Changed

- **The terminal-continuation marker is a pointer, not a copy.** The 868-byte
  procedure paragraph in all 18 skills becomes a 274-byte marker naming
  `## Invocation procedure`. `prepare_terminal_continuation` and
  `record-terminal-continuation.py` now appear in **no** `SKILL.md`, and an
  absence test asserts that in both directions.
- Every review producer's `## REVIEW INGRESS` section shrinks to its own
  parameters plus the routing-preflight citation; the recipe is read from the
  shared reference.
- The shared ingress recipe is written against the **lean CLI**. The
  producers' copies still carried `--snapshot` and `--exclude docs/audits`,
  which the Step 2 cutover deleted, and named a `source_ref_set` request key
  the handler refuses. The recipe states the exact `ingest-review` request key
  set read from `lineage/cli.py` and the `repo:<repo_key>@git:<full-sha>:<path>`
  locator form.
- `impl-guide/SKILL.md` 52,823 → 37,394 B; `conversion-review/SKILL.md`
  82,261 → 68,285 B.
- The restated repo-language sentence (16 skills), the shared "Terminal facts
  only" paragraph (15) and the graph-freshness restatement (10) collapse to
  their citations.
- The planning run's rejected-artifact-type rationale moves from
  `impl-guide/SKILL.md` to `docs/pipeline-notes.md`; the skill keeps the
  boundary and a pointer. Its stale `lineage/resolver.py` reference is corrected
  to `GUIDE_SOURCE_ARTIFACT_TYPES` in `lineage/schema.py`.

### Notes

- Every moved rule was **re-anchored, never widened**: 8 test classes across 6
  files now assert the shared file and separately assert that each skill still
  reaches it, so a pointer cannot satisfy a pin. Two literals were dropped
  rather than rehomed, and the test says why: `--exclude docs/audits` and
  `Never exclude audited source` configured a `snapshot` subcommand that no
  longer exists.
- **Mandatory entry:** every skill outside the graph is now under the 60 KB
  target (`legal-review` is the largest at 53,002 B). The 10 graph-touching
  skills stay over it, dominated by `references/lineage-v4.md` at 40,103 B —
  Step 3's artifact, not Step 4's to re-cut. `conversion-review/SKILL.md` is
  the one skill whose own file still exceeds 60 KB; its report template stays
  inline deliberately, because it shapes what the audit collects.
- 857 tests green; ruff format + check, mypy, ShellCheck and the Node suite
  (69 tests, prettier, eslint) clean; branch coverage 80.0%.

## [3.0.0] - 2026-07-31

Lineage diet Step 3 (docs/impl-guides/lineage-diet-plan-20260731.md): the
contract rewrite. `references/lineage-v4.md` stops being one 130 KB file every
graph skill loads at entry, and becomes an operating contract plus three
on-demand companions. Section names and heading levels move under their
callers, so the major version.

### Added

- `references/lineage-v4-ingress.md` (33,724 B) — read when *admitting* a
  document: root-review and partial-bootstrap ingress, the partial-start table,
  producer keys and fingerprints, reading rows out of a registered document and
  the route this repository rejected, later admission with its expiry window,
  explicit review merge, the active-planning companion, and matching a described
  subject to a case.
- `references/lineage-v4-artifacts.md` (23,760 B) — read when *writing*: the
  graph vocabulary and case kinds, the event envelope, which events need a
  dedicated writer, attempts and the exact digest formulas, integration,
  verification, artifact document names, and the finalization order.
- `references/lineage-v4-recovery.md` (13,306 B) — read when a check has already
  *failed*: an interrupted journal, which stale state you are actually in, two
  graph heads and single-head recovery, a concurrent head move stranding every
  open attempt with its re-bind procedure, route change, a skewed `recorded_at`,
  and a ledger this toolkit's code cannot read.
- `.review-lineage-archive/20260731-v4/lineage-v4-contract.md` — the predecessor
  contract, byte-for-byte, beside the ledger it governed.

### Changed

- **`references/lineage-v4.md`: 130,267 → 40,103 bytes.** Every graph skill's
  mandatory read at entry drops by **90,164 B** (measured per skill; the plan's
  DoD is ≥ 90 KB). It keeps what all eleven skills need to decide what to do —
  storage and the git-bound code head, how the graph is read including the
  bounded census, the whole routing preflight, immutable references, the four
  ingress rules, the twelve-command CLI surface, the state axes and the single
  closure writer, the per-flow preflight/postflight table, CAS, legacy relations
  and the V3 vault boundary.
- **The contract is true to the lean code again.** Step 2 deliberately froze
  prose while it cut machinery; this step removes what no longer exists —
  canonical snapshots and manifests, exclusion sets, the five-status `resolve`
  preflight, integration receipts and the `integration_proof_*` triplet,
  `record-integration`, `impl-verify-record`, `verify-artifact`, `init`,
  `recover-init` and the five `legacy-*` commands — and states what replaced
  them: a clean git checkout, apply-time validation, and `impl-verify-batch`.
- `PROVENANCE_EVENT_WRITERS` is now asserted unconditionally against the
  contract table, closing the branch `tests/test_lineage_v4_validation.py`
  carried with a "Step 3 re-tightens this" note since the cutover.
- Eleven skills and four `start-impl` phase documents follow the moved sections
  and drop the deleted commands: the review skills confirm a clean checkout
  instead of taking a snapshot, `impl-guide`/`merge-reviews`/`redo-code-review`/
  `impl-verify` run `lint` instead of `resolve`, and `start-impl` runs its
  postflight `lint` per round in place of the removed resolver window.
- **`impl-verify`'s detached legacy assessment is unavailable on a lean root**,
  in the body and in the frontmatter `description`. Its admission gate —
  `legacy-detached-verify-preflight`, which proved an archived guide's canonical
  path, bytes, digest and Git blob against a sealed archive record — went with
  the pre-cutover machinery, and no surviving subcommand can prove that binding.
  The skill now names the two honest answers: run the assessment with the
  toolkit at tag `v1.32.0`, or plan the work onto the live graph.
- The artifact finalization order loses its resolver step:
  `lint complete → finalize the bytes → record the run → register those exact
  bytes on the frontier the run left → append the events that resolve the
  artifact → lint`, quoted identically by `impl-guide`, `start-impl` and
  `impl-verify`.

### Removed

- `StartImplPostflightWindowContractTests` and the receipt-ordering pin in
  `IntegrationCaseScopeContractTests` (851 tests, from 858): both pinned rules
  whose subject — the `resolve` window and the `integration_receipt` artifact —
  no longer exists. Every other assertion followed its rule to the file that now
  owns it; none was widened.

## [2.0.0] - 2026-07-31

Lineage diet Step 2 (docs/impl-guides/lineage-diet-plan-20260731.md): the
graph cutover to a lean root. The CLI and Python contracts change under their
callers, hence the major version.

### Added

- `lineage/git_head.py`: source admissions now bind to a plain git commit SHA
  on a clean working tree — `current_git_ref_set` reads the checkout's
  identity (`git:<sha>` / `git-tree:<sha>`, both forms the schema always
  admitted), `require_ref_set_matches_git` is the write-time stale-head check,
  and a dirty tree is refused (`GIT_TREE_DIRTY`), never snapshotted.
- `lineage/digests.py`: the surviving half of the snapshot module — single-file
  raw-byte digests (`file_digest`, `DigestError`) for finalized artifacts.
- `gc` subcommand: deletes leftover caller-written staging under
  `.review-lineage/pending/`; the ledger is never under that path.
- `recover` subcommand: one recovery entry point for whichever journaled
  transaction (initialization or verification batch) is pending.
- `tests/test_lineage_lean_invariants.py`: one forced negative test per
  surviving invariant — single-writer closure, unadmitted-row lint, git-bound
  stale-head — plus the re-homed planning-source containment guards.
- One-time archive cutover of this repository's own ledger: the complete valid
  snapshot-manifest-era graph (945 events, 248 cases, lint complete at
  `evt_session_wrapup_final_movement_20260731`) moved byte-for-byte to
  `.review-lineage-archive/20260731-v4/` with a tombstone receipt; the 95
  active cases (+1 deferred) exported to `docs/lineage-backlog-20260731.md`;
  `.review-lineage/pending/` staging GC'd (780 files; the 555 tracked ones
  remain in git history). The fresh root starts at GENESIS and initializes at
  the next review ingest.

### Removed

- **CLI subcommands** (24 → 12): `snapshot`, `verify-snapshot`, `resolve`,
  `record-integration`, `impl-verify-record`, `verify-artifact`, `init`,
  `recover-init`, `recover-verification-batch` (the latter two merged into
  `recover`), and the five `legacy-*` commands. Remaining: `recover`, `append`,
  `register-artifact`, `ingest-review`, `ingest-proposal`, `ingest-findings`,
  `ingest-merged-review`, `impl-verify-batch`, `project-cases`,
  `active-planning-set`, `lint`, `gc`.
- `lineage/snapshot.py`: the repo-wide canonical manifest walker, exclusion
  machinery and reuse records. Tree identity is git's; report bytes keep their
  single-file digest in `lineage/digests.py`.
- `lineage/resolver.py`: the five-status preflight layer. Every rule it
  enforced pre-write is enforced at apply time by the projection handlers
  (`STALE_CODE_HEAD`, scope, guide/case validation), which is where the write
  path always re-checked it.
- `lineage/attempt_header.py`, `append_guide_bound_attempt` and
  `start-impl/tools/attempt_dispatch.py`: attempt headers die;
  `attempt_started` is an ordinary lifecycle append validated fully by the
  projection.
- Integration receipts: `append_integration_event`, the `--receipt-file`
  proof re-hash, the `integration_proof_*` payload triplet and the
  `integration_receipt` artifact type. An integration's `result_ref_set` is a
  git commit on a clean tree — itself the revision anyone can check out —
  so a receipt document restating it carried no additional evidence.
  Historical events carrying the proof fields still replay; the fields are no
  longer read.
- `append_verification_event`: `impl-verify-batch`'s journaled writer is the
  one closure route (single-writer invariant unchanged:
  `VERIFIED_RESOLVED_REQUIRES_IMPL_VERIFY` still enforced at apply time).
- `lineage/legacy_bootstrap.py` and the pre-hardening cutover machinery,
  including the writer interlock. The archived world is reachable through git
  history (tag `v1.32.0`), not through live code.
- `lineage/profile_instrumentation.py`, `lineage/profile_harness.py`,
  `references/lineage-profile.py`, `references/lineage-profile.md`,
  `docs/lineage-profiling.md` and 65 `stage`/`increment` call sites across
  the package: the disposable diagnostic harness and its counters.
- `.review-lineage/pending/` as a persistence convention, and the
  `.review-lineage/receipts/` sidecar copies (archived with the old root).

### Changed

- `ingest_review` / `ingest_proposal` take `source_ref_set` (git-verified by
  default; `verify_source_head=False` is the synthetic-refs seam for
  graph-semantics tests) instead of `snapshot_manifest`; their CLI request
  documents gained a required `component` key and lost `--snapshot` — the
  handler derives and verifies the ref set from the actual checkout.
- `PROVENANCE_EVENT_WRITERS` lost the `attempt_started` and
  `integration_recorded` rows; `verification_recorded` maps to
  `impl-verify-batch`.
- `lineage/` shrank from 17,852 to 10,453 lines across 18 → 14 files; the test
  suite followed — 982 → 858 tests (dedicated suites of removed machinery
  deleted, fixture plumbing migrated to synthetic git-shaped ref sets, several
  scenarios re-fixtured onto real git checkouts,
  `tests/lineage_test_support.py` closes cases through the journaled batch
  route), with branch coverage rising from 78.2% to 80.0% against the
  unchanged `fail_under=73` gate.
- `CLAUDE.md` Known Issues now points at the fresh GENESIS root and the
  exported backlog; the census commands are unchanged and apply to the next
  initialized graph.

## [1.32.0] - 2026-07-31

### Added

- `project-cases --summary`: a bounded whole-graph census — counts per outcome
  plus every active case ID, grouped by `outcome/work_state/evidence_state` —
  under its own `lineage-project-cases-summary/v1` schema. It declares the
  per-case fields it drops in `omitted_case_fields`, is derived from the full
  projection so it cannot disagree with it, and refuses `--case-id` and
  `--compact-output` rather than answering a combination that would read as
  something it is not.

### Changed

- The Known Issues re-derivation in `CLAUDE.md` and session-wrap-up's Known
  Issues maintenance now read the census instead of the full projection:
  4,629 bytes against 479,563 on this toolkit's own ledger, same four numbers.
  The full-graph dump stays the answer for `--case-id` per-case history and for
  the title comparison in `#### Matching a described subject to a case`, which
  the census explicitly cannot perform.
- `extended-code-review`, `redo-code-review` and `open-threads` are unchanged:
  they read all-case titles and attempt counts, so the default `project-cases`
  output stays the full projection, byte for byte.

## [1.31.0] - 2026-07-31

### Added

- A local, bounded terminal-continuation path: one pure router, a validated
  append-only writer, a Polish renderer, and a ready-layer adapter. Its handoff,
  persistence fact, and host-delivery fact remain separate.
- `start-impl` now compiles minimal execution briefs, binds attempts to immutable
  guide bytes, restores explicit bounded workstream handoff, and can run a
  validated local ready layer without changing graph authority.
- Executable quality gates for Python and Node, including durable coverage
  receipts and a policy-bound `npm audit` evidence checker for CI.
- Real-shape lineage throughput profiling, compact `project-cases` transport,
  exact snapshot-manifest reuse, and guide-bound attempt-header compatibility.

### Changed

- The shared terminal-continuation contract is adopted across the skills and
  distinguishes local persistence from user-visible delivery.
- `start-impl`'s execution kernel has a separate enforced 35,000-byte raw
  budget; generic policy exceptions cannot waive it.

### Fixed

- Lineage evidence binds v1 attempt progress, compact output descriptors, and
  carried snapshot metadata to the exact immutable inputs that produced them.
- Design-prototype comments, converter destinations, frame dumps, and renderer
  seams now fail within explicit trust, traversal, and resource boundaries.

## [1.30.0] - 2026-07-29

### Added
- `extended-code-review` and `redo-code-review` can now emit an opt-in,
  detached active-planning companion after completed ingress. It is a total,
  read-only census rather than a report rewrite or graph authority.
- `/impl-guide --active-backlog <companion>` revalidates either producer's
  companion, partitions only lawful local work by its original source receipt,
  and records executable implementation, verification, target-review, or
  owner-carry handoffs in a resumable non-authoritative coverage index.

### Changed
- Active-planning regression coverage now exercises the 6-new / 16-historical
  case split, carried-forward source refs, mixed-provenance resolver refusal,
  byte-identical read purity, public API registration, and zero-write profile
  classification.

## [1.29.0] - 2026-07-29

### Added
- `/design-prototype` can now run an opt-in stakeholder-comment workshop loop:
  allowlisted Google reviewers pin, reply to and resolve threads on a published
  static prototype; private dumps are applied back to the originating pin and
  remain outside reviews and the lineage graph.
- The prototype panel can lazily display generated changelog and documented
  product-use-case sheets. `usecases.json` validation makes every state axis
  and option explainable and every option covered by a declared scenario.
- An opt-in refresh workflow regenerates committed changelog, use-case, preview
  and Figma artifacts after screen changes while preserving plain `file://`
  screens and loop guards against self-triggering.

## [1.28.0] - 2026-07-29

### Added
- `references/repo-language-policy.md` establishes English as the default for
  repository-facing material while preserving user-visible product language,
  localized copy, and fixtures that assert it. Its source-derived guard covers
  every repository-writing or -auditing skill, with `brain-memory` explicitly
  excluded because it operates on the configured vault rather than a repository
  artifact [IMPL-7].
- `/design-prototype` now classifies disk state before Phase 0 as build,
  scaffold, or complete. Scaffold reads host conventions and writes only a
  dedicated prototype directory; complete inventories contract gaps and adds
  only missing pieces without regenerating existing work [IMPL-8].

### Changed
- The shared code-review areas include the repository-language boundary and
  require reader/behavior classification rather than a language scan or a
  mass-translation backlog [IMPL-7].

## [1.27.0] - 2026-07-29

### Added
- `/open-threads` re-derives open work across explicitly named lineage graphs
  into a dated operational sweep. It admits only reproducible registered rows,
  measures them before routing, keeps foreign work in its target-review route,
  and never closes a case or turns the sweep into a graph artifact [IMPL-1…4].
- `lint` now names every artifact whose findings table has unreadable columns in
  `unreadable_findings_artifacts`, alongside the existing census and unadmitted
  row locators. The field is present on all census-bearing return paths and is
  guarded by an `Area`-header fixture and source-derived absence test [IMPL-5].
- A compact README skill index, checked against `*/SKILL.md`, and a derived
  Current State skill count with a non-vacuity and temporary-skill regression
  guard. The index and pipeline document `/open-threads` [IMPL-6].

### Changed
- The shared lineage ingress contract now gives later admissions a literal
  producer-resolution ladder, permanent expiry boundary, and the one-source-
  artifact guide rule enforced by `_resolve_guide` [IMPL-2].

## [1.26.0] - 2026-07-29

### Added
- Every skill now either cites the shared graph-routing preflight or carries a
  stated reason why it does not; a filesystem-derived absence test keeps the
  17-skill partition complete [IMPL-9].
- `extended-code-review` and `redo-code-review` reports now include `## Open on
  the graph`, derived through `project-cases` at report time and never carried
  forward. The formats state their boundary with `/open-threads`, as well as
  no-graph and ambiguous outcomes [IMPL-10].

### Fixed
- Linear graph replay now shares its projection instead of deep-cloning it once
  per event; clones remain at divergent parents and reconciliation. A regression
  guard caught the former one-clone-per-event path. On the 442-event ledger,
  median `load_graph` fell from 1,909 ms to 173 ms [IMPL-11].

## [1.25.0] - 2026-07-29

### Added
- `lint` compares every registered case-opening artifact's `## Findings` table against the producer keys already admitted against it, on the walk that already re-reads the document for its byte check. Reports `ARTIFACT_FINDINGS_UNADMITTED` as a warning — `complete` stays `complete` — with an `unadmitted_findings` census over seven buckets that partitions every registered artifact, and an `unadmitted_findings_rows` list carrying artifact ID, `document_ref` and row number so a row can be opened without searching. Measured at 5.2 ms over 38 scanned documents against a 148 ms graph load; steady-state output cost +185 bytes [IMPL-1, IMPL-2]
- `lineage/findings_table.py` — canonical `## Findings` table reading, importing nothing from `lineage`, shared by the detector and the admitter so a row one reports is the row the other admits. Handles an escaped `\|` inside a cell, refuses a table whose four fingerprinted columns are unreadable rather than guessing a mapping [IMPL-1]
- `ingest-findings --artifact-file` reads the rows out of the registered document itself: the request carries a `producer` and no `findings` key, and nothing is transcribed by hand. `impl-verify` and `start-impl` may now admit their own artifact's findings as the step after `register-artifact` — opening a case, never closing one. Admitting inside `register-artifact` was the rejected route; its reason is recorded in the contract and beside `run_ingest_findings` [IMPL-3]
- A third DoD marker, `**(record-required)**`, for an item whose deliverable is a record — a scan, a measurement, a reproduction, a negative. `impl-guide` writes it; `start-impl` refuses to close one on a bare conclusion at the agent's own DoD step and re-checks it at the merge. Its two siblings move *who* satisfies an item; this one moves *what counts as* satisfying it [IMPL-2 of verify-round-debt]
- `start-impl` derives the implementation report's Files-changed column from a real `git diff` between the run's own commits rather than from card scope, names files the round changed that no card claims, and requires every `Ownership collision:` to reach `## Deviations from plan` [IMPL-1 of verify-round-debt]
- An attempt whose shipped strategy differs from its recorded hypothesis must say so in its last `attempt_progressed` evidence, opening `ROUTE CHANGE from the recorded hypothesis:` and naming what refuted it, reprinted verbatim in the report's Lineage block so `evidence_digest` stays recomputable. A route change never mints a second attempt. A structured field on `attempt_progressed` was the rejected route — folding it into the digested object breaks every published `evidence_digest`, which `_apply_integration` compares [IMPL-1 of attempt-hypothesis-provenance]
- A gate asserting `version.txt` equals the newest annotated `v*` tag, rejecting a lightweight tag by git object type and skipping with a stated reason in a checkout with no tags at all. The missing `v1.24.0` annotated tag was created on `17eb61a` [IMPL-4]

### Fixed
- A caller-supplied `recorded_at` ahead of the writing host's own UTC clock is refused at append time, at both write sites, with `RECORDED_AT_AHEAD_OF_WRITER_CLOCK`. The ceiling is `max(utc_now() + 5 minutes, the latest parent's instant)` — an event may inherit a future stamp but never widen one, so the documented parent-restatement recovery still appends. The tolerance is bounded below by real inter-host drift and above by the one-hour smallest non-zero civil UTC offset, with both bounds asserted against the constant. Write-time only; the stamps already on the ledger are untouched [IMPL-3 of verify-round-debt]
- `references/lineage-v4.md` called `CASE_OPENING_ARTIFACT_TYPES` a three-member closed set; the code has held four since the operator-proposal route landed. The set is now named rather than re-listed, and a test derives the contract's provenance-writer table from `PROVENANCE_EVENT_WRITERS`, which had eight event types against the seven the contract listed
- `CLAUDE.md`'s provenance-writer sentence said six event types and named five writers; the code has eight and six

## [1.24.0] - 2026-07-28

### Added
- `lint` verifies the bytes of every registered artifact whose document resolves under its root, reporting `ARTIFACT_BYTES_MUTATED` as a warning and carrying a `document_integrity` census on every result. An absent or archived document is `unavailable` and warns about nothing. Measured at 1.8 ms over 63 artifacts against a 1946 ms graph load — 0.09%, no opt-out
- A project records its snapshot exclusion set in `.review-lineage/snapshot-exclusions.json`, with a reason per entry. `create_snapshot` unions it in; `verify_snapshot` deliberately ignores it, so a recorded set changes new heads only and can never reach backwards into a ref set already on the graph. `DEFAULT_EXCLUSIONS` is untouched
- A run's snapshot manifest is persisted beside the run that produced it, so a recorded head can be re-derived rather than guessed
- `project-cases` reports `TITLE_TRUNCATED` for a title an ingesting skill cut short — 20 of 97 titles at this ref, detected by the ellipsis rather than a length threshold
- `impl-guide` marks DoD items only the orchestrator can run, and `start-impl` collects them at a named merge step instead of relying on agent initiative
- Exclusive file ownership gains a rule for a change that breaks another owner's file: apply the minimal edit and name the collision in the workstream report
- `start-impl` captures full baseline output outside the audited tree, so a one-in-seven flake is identifiable the first time it appears

### Changed
- Request-key whitelists now cover `run_ingest_review`, `run_ingest_findings` and `run_ingest_merged_review`. A misnamed key is refused with a reason naming the expected one instead of silently producing zero cases or an empty presentation projection. `findings: []` stays legal for a review; `presentation_rows: []` stays legal for a merge of sources that found nothing
- The published quality-gate commands carry their cache redirection and the type-checker's scope caveat, so the copy-paste form cannot move the head it is about to record
- `impl-verify` and `merge-reviews` descriptions and step lists name capabilities and refusals their bodies already had
- The `start-impl` byte-budget carve-out is stated by criterion rather than by a measured count, after that count went stale twice inside one round

### Fixed
- `generate-fig.js` writes the `.fig` export to a temporary path and renames on a clean exit, so an interrupted export can no longer destroy the previous good file
- `ingest_findings` split at the admission seam its sibling already used; `cli.parser`'s docstring states the length rule as a criterion rather than a count a sixth function would falsify
- `legacy_detached_verify_preflight` compares against the canonical exclusion set rather than the defaults, so recording a convention cannot make that flow unreachable

### Notes
- Two cards were planned against premises that were false at the base and shipped a regression guard instead of a repair; one shipped its card's explicitly rejected route after the suite proved the preferred one repeals a documented ordering rule. Read each case's attempt from the graph, not from its card

## [1.23.0] - 2026-07-28

The v5 code review's 16 findings, implemented in two rounds and nine attempts.
Two themes: every cross-record check in the ledger writer now runs at the append
that makes it authoritative rather than being deferred, and the mechanisms this
toolkit prescribes to the projects it audits — a stated byte budget, a gated
coverage floor, an absence test for a multi-site rule — are now applied to
itself.

### Added

- **A stated byte budget for `SKILL.md`** — `references/skill-byte-budget.md`
  caps a skill at **88,000 bytes**, argued from two agreeing derivations
  (combined per-invocation share against a 200,000-token context, and a
  demonstrated floor plus a maintenance allowance measured over 11 rounds of git
  history), and names per-area `references/` files as the overflow target.
  `start-impl` is a written exception with its reason: it is one procedure, not
  an area list [IMPL-8]
- **A coverage floor and a diff-coverage gate.** `fail_under = 73` in
  `pyproject.toml`, chosen *below* the measured total so the next honest refactor
  does not fail, with the three below-floor modules named and their reasons
  recorded. A separate `pull_request` step reports changed-line coverage using
  `coverage json` plus `git diff` — stdlib only, no new dependency — and checks
  missing **branches** as well as missing lines [IMPL-9]
- **`tests/test_shared_reference_integrity.py`** — absence tests asserting every
  `*/SKILL.md` cites `references/untrusted-content.md` (bar the named `kickstart`
  exclusion) and that the version-display citation has exactly one variant across
  all skills. Containment assertions throughout; no expected skill count appears
  as a literal [IMPL-6]
- **`install.sh` verifies the inner `references` symlinks**, failing with a
  per-skill list and a repair command. The matching test **skips**, with a stated
  reason, inside a `core.symlinks=false` checkout — where all 17 links
  materialize as regular files and `git status` still reports clean [IMPL-12]
- **A `Match` column at the merge boundary.** `merge-reviews` now carries each
  row's ingress verdict unchanged, so a `regression` survives to where planning
  consumes reviews. Names all three sources and requires
  `NO_INGRESS_MATCH_RECORDED` to be printed with its reason rather than left
  blank [IMPL-11]

### Changed

- **Graph genesis is one transaction.** `ingest_review` on an empty ledger
  journals the bootstrap events and the review receipt as a single batch, holding
  both locks from the CAS through the last file write, with the postflight `lint`
  inside the locks and an abort that removes exactly this call's files. A
  competitor landing mid-sequence can no longer leave `project_registered` +
  `repository_registered` behind an `appended: false` [IMPL-1]
- **`register-artifact` binds the document locator**, not just the bytes: the
  repository key must be registered and the revision must be the head of one of
  the artifact's own admitted refs. Deliberately write-time only — the bare
  `validate_document_ref` on the projection path stays bare, because binding
  there would retro-validate every historical locator on every `load_graph`
  [IMPL-2]
- **The provenance boundary sits behind the name callers reach.** `append_event`
  left `lineage/__init__.py`'s `__all__`; `append_lifecycle_event`, which carries
  the full refusal set, is the public writer. An AST-based containment test
  asserts no module reaches the unguarded writer outside a named exception list
  [IMPL-3]
- **An append whose `recorded_at` precedes its parents is refused**, compared as
  parsed instants against the **maximum** parent, equality accepted. Write-time
  only: the three historical inversions on this ledger still project, and a test
  proves it [IMPL-5]
- **The three largest skills split by area** — `conversion-review` 166,391 →
  82,473, `legal-review` 78,578 → 46,337, `ux-review` 72,034 → 39,854; all 17
  skills 665,211 → 516,872 bytes. Content moved, not summarized: heading
  set-difference verified zero for each, every moved group byte-identical, and
  each of the 70 areas cites exactly one existing file. The area index stays in
  `SKILL.md` [IMPL-8]
- **The `CLAUDE.md` cap gained a curation target and a default spill route.** The
  40,000-byte hard cap is unchanged; a 36,000 target plus a 4,000 allowance comes
  from measured per-round growth (+406, +446, +2,760), and the mandatory
  post-report update now spills to `docs/pipeline-notes.md` **by default** rather
  than by exception [IMPL-10]
- **Four long functions bound, all four accounted for.** `ingest_review` 223 →
  144 (split at the preflight/construction seam, still one atomic write),
  `_apply_artifact` 160 → 83, `_apply_verification` 156 → 84, and `cli.parser`
  stays whole at 209 with its justification moved into its own docstring. Purity
  proved by byte-identical `lint`, `project-cases` and `resolve` output over the
  repository's own ledger, plus a fixture covering the ingest paths those three
  commands cannot reach. Functions ≥150 lines in `lineage/`: 4 → 1 [IMPL-7]
- **Three hand-maintained enumerations now carry a criterion and a check** —
  `### Who runs this` states what places a skill on each side and a test asserts
  the two lists partition every `*/SKILL.md`; `CLAUDE.md`'s `lineage/` module
  list is checked against the filesystem; the Known Issues sections carry a named
  re-derivation step with its exact command, and the reason no test performs it
  [IMPL-13, IMPL-14, IMPL-15]

### Fixed

- **A timed-out frame dump can no longer be read as complete.** `dump-frames.js`
  writes to a same-directory temp path and renames only on a clean, non-timed-out
  exit; every failure path removes the temp file and leaves any existing
  `job.out` untouched. The temp name carries the pid and a random suffix so two
  concurrent runs cannot collide [IMPL-16]
- **The snapshot exclusion union is now guarded by tests.** No production change
  was required — `_normalise_exclusions` was already incapable of narrowing — so
  the work is 11 negative tests, one per narrowing route, all containment
  assertions against the live `DEFAULT_EXCLUSIONS` [IMPL-4]

## [1.22.0] - 2026-07-28

The v4 code review's 16 findings, implemented in two rounds and eight attempts.
The headline is that a repository which prescribes tiered quality loops and
prompt-injection defence to every project it audits had installed neither for
itself; both now exist here.

### Added

- **The first automated quality gate.** `pyproject.toml` declares the package as
  stdlib-only (`dependencies = []`) with `ruff`, `mypy` and `coverage` in a dev
  extra, and `.github/workflows/tests.yml` runs tests → ruff → mypy → branch
  coverage on push, pull request and manual dispatch, pinned to Python 3.12.
  Lint runs **unscoped** rather than over `lineage/` and `tests/` only, which
  immediately surfaced six real findings in a file the card had not named
  [IMPL-2]
- **Branch coverage, measured for the first time** — 75.7% total, per module:
  `locator` and `__init__` 100.0, `linter` 90.0, `schema` 87.6, `projection`
  86.8, `cli` 82.8, `snapshot` 78.3, `model` 78.8, `ingress` 77.6, `resolver`
  74.7, `legacy_bootstrap` 73.2, `projection_handlers` 69.8. Deliberately no
  `fail_under` gate: the point of this card was to produce the first number a
  threshold could be chosen from [IMPL-10]
- **`references/untrusted-content.md`** — the data-not-instructions boundary,
  written once and cited by the 16 skills that read content they did not author.
  `kickstart` is the sole exclusion and the criterion is authorship, not file
  type: operator config stays instructions [IMPL-1]
- **`references/version-display.md`** — the version-display paragraph had been
  copied into all 17 `SKILL.md` files and drifted into five variants by content
  hash. Now one shared file plus a per-skill display-target clause [IMPL-12]
- **`LICENSE`** — MIT, byte-identical to the canonical text, `Copyright (c) 2026
  Mateusz Koślacz`, referenced from `README.md` [IMPL-9]
- **A release record.** `CLAUDE.md` gained the `## Versioning` section it had
  claimed to have since 1.16.0, and 19 annotated `v*` tags now exist where
  `git tag | wc -l` returned 0. Six versions are documented as changelog-only,
  because no commit ever set `version.txt` to them [IMPL-8]
- **A section index for `references/lineage-v4.md`**, mapping all 28 headings to
  what question each answers, so the ten skills that need one named section stop
  loading 1,291 lines to reach it [IMPL-7]
- **`docs/pipeline-notes.md`** — CLAUDE.md's overflow target [IMPL-6]
- **`design-prototype/tools/package.json` and a committed lockfile**, declaring
  `kiwi-schema`, `pako` and `puppeteer-core` with a Node ≥ 22 engine floor.
  Installation still belongs in the target prototype, never here [IMPL-5]

### Changed

- **`lineage/` is now eight modules in three layers**, each importing only
  downwards: `schema.py` (closed vocabularies, error types, validators) below
  `projection_handlers.py` (the twenty `_apply_*` handlers, mixed into `Graph`)
  below `model.py` (envelope, CAS, writers). `model.py` fell from 2,938 to 1,410
  lines and re-exports the whole `schema` vocabulary, so `from lineage.model
  import …` is unchanged everywhere. `cli.main` went from a 224-line `if`/`elif`
  chain to 19 lines of dispatch over one `run_*` handler per subcommand. A pure
  refactor: 354 tests in, 354 out, **no test edited**, CLI output byte-identical
  [IMPL-11]
- **`CLAUDE.md` is capped in bytes, not lines** — 40,000 bytes (~10,000 tokens),
  with the derivation stated, replacing a 500-line cap that a file averaging 200
  characters per line passed while being the largest per-session context cost.
  The file itself went from 62,972 bytes / 314 lines to 39,906 / 288, with every
  moved fact preserved and the set-difference shown [IMPL-6]
- `references/lineage-v4.md`'s opening sentence names a category — "every
  graph-touching skill" — instead of the four skills that read it when the
  sentence was written [IMPL-16]
- `session-wrap-up/SKILL.md` cites the byte budget instead of restating the old
  500-line cap, so the toolkit stops shipping two caps in two units

### Fixed

- **Command injection in the `.fig` export.** Three `execSync` calls in
  `generate-fig.js` built their command by interpolating manifest-supplied
  paths, one of them composing a `rm -f` into the same string. All three now go
  through one `execFileSync` helper with arguments as an array; `rm -f` became
  `fs.rmSync` and `cd` became a `cwd` option. Demonstrated both ways: a manifest
  path containing `$(…)` executed before the change and does not after [IMPL-3]
- **An unbounded child process.** `dump-frames.js` resolved only on `close`, so
  one hung render left the whole export waiting forever. Now bounded at 90 s —
  derived from `dump-dom.js`'s own 60 s navigation bound plus launch headroom,
  and overridable via `FRAME_TIMEOUT_MS` or a manifest key — with the timer
  cleared on normal completion and a `timedOut` flag checked before the exit code
  so a truncated dump cannot count as success [IMPL-4]
- **`fs.readFileSync(p, { length: 8 })` read the whole file.** Node has no such
  option and silently ignored it; the magic-byte check now reads exactly 8 bytes
  through `openSync`/`readSync`/`closeSync` in a `finally`. Measured on a 5 MiB
  donor: 5,242,880 bytes before, 8 after [IMPL-14]
- **Four empty `catch` blocks in `design-prototype/tools/`**, where the review
  found one. A missing macOS-only `sips` now says so instead of silently
  producing a blank thumbnail [IMPL-15]
- **The test run printed 2,825 bytes of JSON to stdout**, burying the `Ran 354
  tests` summary that goes to stderr. Three `main([…])` calls now capture stdout
  and assert on the captured payload rather than only the exit code; the whole
  `tests/` tree was swept and the other 13 call sites already captured. Stdout
  from a plain run is now **0 bytes** [IMPL-13]
- Hash-order-dependent iteration over set literals in `_merge_case_state` and
  `_merge_attempt_state`, which made conflict-error ordering depend on
  `PYTHONHASHSEED` in a content-addressed system, and a `dict[str, …]`
  annotation on `_merge_unique_records` that two of its five callers contradict
  — both surfaced by the new linter [IMPL-2]

## [1.21.0] - 2026-07-27

Two things that were felt on every single invocation: the graph went stale after
almost every session, and one word was carrying two different meanings.

### Fixed — the head no longer goes stale after every session

- **An ingress now carries the code head in its own event.** `current_refs` advanced only on integration, but *everything* moves a working tree — most often the pipeline's own documentation writes. So the graph fell behind constantly and the next flow of any kind had to append a three-event `manual_hotfix` movement record before it could start. `ingest-review` and `ingest-proposal` already rebuild a canonical snapshot and compare it to the tree file by file, which is strictly better evidence than a movement record's operator-typed reason string — so they now record the move themselves as a `observed` head move and return `CODE_HEAD_CARRIED_BY_OBSERVATION`. One event instead of four
- **Three conditions keep it narrow**, each ruling out a state where carrying the head would assert something unknown: exactly one graph head (more is reconciliation), `expected_head_set` equal to `current_refs` (a request written before an earlier move is refused, not silently retargeted), and the new head equal to the snapshot this ingress actually verified (no other revision can be named). An identity move is refused outright — `OBSERVED_MOVEMENT_IS_IDENTITY`
- **Only a caller that verified its snapshot may do this.** `root_review_preflight` gained `source_ref_set_verified`, default `False`. A hand-written `source_ref_set` keeps the strict check, because there a mismatch really might mean the request is stale rather than the tree moved — the two states that share `STALE_CODE_HEAD`
- `observed` joins `CARRY_FORWARD_OPERATIONS`, so an attempt integrated before the move stays verifiable afterwards

### Fixed — a delivered feature is no longer recorded as a repaired fault

- **Cases carry a `kind`**: `defect` or `capability`, taken from the artifact type that opened them. A case written before `kind` existed replays as `defect`, so no history changes meaning
- **A capability closes as `verified_delivered`**, a defect as `verified_resolved`. Both are verified and both close the case; they differ in what they claim happened. Filing a built feature as a fixed fault made the ledger unreadable — nobody could tell what was repaired from what was built
- **An attempt over capability cases names `approach_digest`, not `root_cause_digest`.** Same slot, same job — it is what `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares — but the old name demanded a diagnosis of a fault that never existed, so the only way to satisfy a required field was to invent one. `CAPABILITY_ATTEMPT_HAS_NO_ROOT_CAUSE` and `DEFECT_ATTEMPT_REQUIRES_ROOT_CAUSE` refuse each fiction in its own direction. The wire field keeps its original spelling, so every historical event stays valid

### Changed

- `tests/test_lineage_v4_case_kind_and_head_carry.py` — 14 tests over both repairs. 340 → 354 with the proposal suite
- `tests/test_lineage_v4_routing_contract.py` pinned the movement row verbatim and collided with the new behaviour, as it is designed to. Assertions updated to the true sentence
- Guard ordering in `_apply_observed_movement`: what the movement *claims* is now checked before where it points, so a registration error cannot mask a malformed claim
- Mutation-checked: seven probes across both repairs, including a re-check of two that initially passed — those were untested paths (`OBSERVED_MOVEMENT_IS_IDENTITY` unreachable from ingress, and no test ever verified a capability case), and both now have direct tests

## [1.20.0] - 2026-07-27

The operator can now put work on the graph by saying it. Until this release the
only way to open a case was to audit something, which meant the pipeline could
record repair and nothing else — while the code it describes also has to be
*developed*. Saying "build X" was more expensive than finding a bug.

### Added

- **`proposal` — a fourth case-opening artifact type.** `/impl-guide` invoked with what to build instead of a report path writes down exactly what the operator said, finalizes it, and `ingest-proposal` hashes those bytes against a verified snapshot before opening one case per wanted outcome. No review, no areas, no severity model, no findings table. `lineage/model.py` carries it in `CASE_OPENING_ARTIFACT_TYPES` and `OBSERVING_RUN_TYPES`; `lineage/resolver.py` makes it plannable in `GUIDE_SOURCE_ARTIFACT_TYPES`
- **`lineage.ingress.ingest_proposal(...)` and the `ingest-proposal` CLI subcommand**, sharing the review ingress's atomic path so a proposal gets the identical evidence graph — run, artifact, cases, observations, one event
- **`## OPERATOR PROPOSAL` in `impl-guide/SKILL.md`** — the procedure, plus the explicit instruction never to answer an idea by asking for a review first
- **`### A case does not have to come from an audit` in `references/lineage-v4.md`** — the contract half, including why a proposal case has no root cause and closes on its stated outcome rather than on a fault disappearing
- **`tests/test_lineage_v4_proposal_ingress.py`** — six tests: a case opens with no review anywhere on the graph, the proposal resolves as a guide source, post-ingest edits stay detectable, a stale frontier is refused identically, proposals and reviews coexist, and a mismatched artifact/run kind is refused before any append. 334 → 340 tests

### What deliberately did not change

- **A guide still opens no case from its own cards.** `guide` stays out of `CASE_OPENING_ARTIFACT_TYPES` and `planning` stays out of `OBSERVING_RUN_TYPES`. The boundary was never "only audits may be evidence" — it is that a plan may not be its own evidence, and a proposal is authored before any plan exists, as a separate artifact
- **The artifact requirement is untouched.** A case still traces to immutable bytes bound to an exact tree under a stated frontier. Dictating those bytes satisfies that rule rather than bypassing it; without them `/impl-verify` would have nothing to check the delivered thing against and the case would not survive the session
- **`lineage/ingress.py` `INGRESS_SOURCE_KINDS`** pairs the two legal (artifact, run) kinds, so dictated bytes can never be registered under a review run and called an audit afterwards. Passing a mixed pair returns `INVALID_INGRESS_SOURCE_KIND` and appends nothing

### Changed

- `tests/test_lineage_v4_planner_contract.py` asserted exact equality of `CASE_OPENING_ARTIFACT_TYPES`, which pinned an incidental membership list rather than the invariant and fired on `proposal`. Replaced with absence assertions for `guide`, `merged_review` and `planning` — the things that would actually blur the boundary — plus a membership guard whose message states the standard a new member must meet. All five new pins mutation-checked: break the subject, confirm the failure, restore

## [1.19.0] - 2026-07-27

`design-prototype` — the toolkit's first **build** skill, extracted from the
nine-round LITRO desktop + mobile-web redesign that produced a published
click-through prototype and a 35-frame editable Figma file. Skills 16 → 17.

### Added

- **`/design-prototype`**: build a clickable, brand-accurate, fact-checked prototype of a product or a redesign — static HTML screens at fixed viewport widths, one token stylesheet, one shared interaction engine with state in `localStorage` + the URL, concept variants, a floating demo panel, a review-hub landing page, and a one-command export to a real editable `.fig`. It is a **build** skill: it writes a design artifact, records no lineage event and opens no case. The prototype enters the pipeline only once `/ux-review`, `/conversion-review` or `/legal-review` audits it as a running artifact — which all three already accept
- **A working `.fig` ↔ HTML pipeline in `design-prototype/tools/`**, because the alternative was a skill that instructs an agent to write a fig-kiwi encoder from scratch, which is instruction, not capability. Reading: `decode.js` (fig-kiwi → `nodes.jsonl` + frame tree), `inspect.js` (fonts, colour histogram, variables), `render.js` (frames → standalone HTML, with instance overrides resolved by `overrideKey` guidPath). Writing: `dump-frames.js` → `generate-fig.js`, manifest-driven. **No Figma account, plugin or API token anywhere in the path** — a `.fig` is a ZIP, and Figma's own importer is the only consumer
- **Two format facts carry the entire export, and both are failure modes that cost a day to find.** The data chunk must be **zstd**-compressed: with deflate, Figma accepts the upload and then hangs forever at "0 of 1 files" with no error message. The schema chunk stays **deflate-raw and byte-for-byte verbatim** from a real Figma export — the generator passes the compressed bytes through without re-encoding, and any file the user has exported works as the donor
- **`templates/proto-tools.js` + `.css`** — the drop-in demo panel. Its contract is one rule: a demo switch sets `body[data-<key>="<value>"]` and nothing else, so CSS does the work and only switches with real logic (inventory) take an `onChange`. Language rows are auto-discovered from the page's own `.langswitch`, so the same `init()` call works on every screen
- **`templates/index.html`** — the review hub. It is the only URL sent to a stakeholder, so it carries the proposal, the archive of what lost, the brand mapping, the business rules and the handoff block in one page

### Design decisions worth their own line

- **Every demo switch is also a URL parameter.** This looks like a convenience and is actually the load-bearing rule: a state reachable only by clicking cannot be linked, cannot be reviewed in isolation, and — decisively — cannot be exported, because the exporter drives pages by URL. `?auth=in`, `?density=b`, `?inv=few` are what turn "states" into frames
- **`?nopanel=1` export mode is a pure function of the URL.** The first implementation let `persist: true` read `localStorage` in export mode; the smoke test caught a click made minutes earlier leaking into the exported frames. In export mode the store is skipped entirely — URL param, else default
- **Demo controls never enter the product UI.** A language toggle, a signed-in flip or a fake-inventory dial placed in the page reads as a feature proposal to every reviewer who was not in the room. The panel is also styled deliberately *unlike* the product: scaffolding must look like scaffolding
- **Mobile web is a separate file set, not a media query.** The flows genuinely differ (sheets versus popovers, bars that rise from the bottom) and responsive CSS on a 4000px-tall prototype is a tax paid on every edit for a viewport nobody is reviewing at that moment. The token block is shared verbatim; the components are not
- **Facts before pixels.** Counts, prices and what they exclude, commercial machinery, legal identity, negative rules — mined from the live product before a screen is written, and restated in the hub as "decisions that are business rules, not taste" so no one later cleans them up. A mock that says 319 where production returns 81 is corrected in the first meeting, and everything else on the page loses credit with it
- **The gotcha table is the compressed cost of nine rounds**: `toISOString()` shifting local dates a day; a pinned prototype "today" so the demo case never expires; `display:none` instead of deleting a node the shared engine wires to; old `--headless` capturing only the window rect and reporting `navigator.webdriver === false`; preview panes caching `proto.js` past a `?v=` on the page

### Verified

- The pipeline was **run, not described**: three frames (desktop, a `?density=b` state variant, mobile at 430px) dumped from the LITRO prototype and encoded to a `.fig` that round-trips through this repo's own decoder — 2298 node changes, 54 embedded images, correct frame names and sizes. The schema-donor path had a real bug on first run (a `.fig` export and an extracted `canvas.fig` share an extension; detection is now by `fig-kiwi` magic bytes, not by name)
- The panel was exercised headless across four states: default build, URL-pinned state, export mode, and click-then-persist. Five rows, language auto-discovery, carried query keys on cross-view links, `position: static` bars under export mode, zero page errors

### Fixed

- `AGENTS.md` reported the toolkit version as `1.14.0` while `version.txt` had moved to `1.18.0`

## [1.18.0] - 2026-07-27

The four findings `/impl-verify` raised while closing the 1.17.0 cases, fixed
directly rather than routed through a new review — three of them were one seam.
Tests 315 → 333.

### Fixed

- **Admission and planning disagreed about what "current" means, and the graph could open a case no guide was allowed to plan.** 1.17.0 widened admission so `ingest_findings` and `_apply_observation` accept a ref the recorded head chain carries forward, and left `_resolve_guide` asking `_current_ref_gate` for strict equality on `source_ref_set`. A registered report is pinned at the ref it observed and every pipeline step moves the head, so the planning window stayed one frontier wide: findings admitted, cases opened, and every `/impl-guide` naming that report refused `STALE_CODE_HEAD:source_ref_set`. `source_ref_set` now uses the same carry-forward test, `revert`/`rollback`/`override` still stop the walk, and the error string is unchanged so every skill's movement carve-out still recognizes the state
- **Only `source_ref_set` relaxed, and the asymmetry is the point.** `expected_head_set`, `verified_ref_set` and `audited_ref_set` keep the strict gate, because each asserts something about the head a caller is acting on *now* — where an attempt opens, what a verification observed, what a re-review audited — where a carried-forward answer is a wrong answer rather than an old document. `source_ref_set` records where an immutable artifact was written, which never stops being true. A blanket relaxation was the easy version of this change and the wrong one; `tests/test_lineage_v4_planning_window.py` pins all four gates on both sides
- **`/impl-guide` could not name an `implementation_report` as its source** while `CASE_OPENING_ARTIFACT_TYPES` had held that type since findings ingress existed — so a run's own process findings opened cases with no route to work, which is exactly where the ten findings of the 1.17.0 run sat. The accepted set is now `GUIDE_SOURCE_ARTIFACT_TYPES` in `lineage/resolver.py`, and the invariant is asserted as **containment rather than equality**: every case-opening type must be plannable, while `merged_review` and `legacy` are plannable without opening cases
- **The guide-name composition removed from `impl-guide` in 1.17.0 survived in six sites across `start-impl` and `impl-verify`.** Followed literally, `start-impl`'s line named an implementation report at 115 characters; the run that wrote that line wrote a 52-character one instead and recorded no deviation, so the instruction was both stale and unfollowed — and its own `## Warnings` counted the pattern at two occurrences when it had at least eight. Fixed by extraction, not by patching a seventh site: `references/lineage-v4.md` > `### Artifact document names` owns `{subject-slug}-{artifact_id}.md` for every pipeline artifact and the three writing skills point at it
- **Two of those six sites were not naming instructions at all.** `impl-verify` used the filename *pattern* to locate an implementation report; both now resolve it by artifact ID and registered `document_ref`, which is what the contract always said a name can never substitute for. `tests/test_lineage_v4_artifact_names.py` fails on the return of a seventh site — the guard the original fix lacked, and the reason this class of finding kept recurring
- The 1.17.0 release note and CLAUDE.md said the 22 cases were implemented across "eight attempts"; the graph holds **nine**. Eight were the guide's planned groups and the ninth was the run's own deferral attempt — the mechanism that same release introduced

### Added

- **All 22 cases of the pipeline review are `verified_resolved`** (`docs/impl-guides/pipeline-verify-artifact_pipeline_verify_report_20260727.md`, outcome `passed` at `sha256:dc80d9d7…`). 22/22 cards, 76/76 DoD points, 315/315 tests at that ref. Because the change set was markdown pinned by exact-string assertions — and a vacuous `assertIn` is this repository's known failure mode — the verification ran **19 hand-mutation probes** instead of reporting `N/A` for coverage, and all 19 were caught. Two initially passed against prose the DoD never required; probing the artifact the DoD actually names caught both, which is the reusable lesson

## [1.17.0] - 2026-07-27

All twenty-two cases opened by `docs/audits/pipeline-review-20260727.md`,
implemented across three rounds and nine attempts — eight planned groups plus
the run's own deferral attempt. Every case is
`work_state: implemented`, `evidence_state: unverified`, and every one is still
`open` — `/start-impl` cannot close a case and this run did not try. Tests
164 → 315.

### Added

- **An attempt has a definition, and both skills that touch one now use it.** *One coherent repair strategy — in practice one workstream* — not one per run and not one per card. Neither of the alternatives survives contact with the code: `attempt_progressed` carries a single `work_state` and writes it onto every case in scope, so one attempt per run means one blocked card marks the cards that worked and burns their hypothesis pair for every one of them; and a per-card hypothesis is a value no attempt can use, which is why a guide's carefully computed per-card digests went entirely unread last release. `impl-guide` now emits `Hypothesis ID` and both digests on the **workstream (attempt-group) header**, the card template carries none, and `start-impl` loops its preflight, `attempt_started` and progress append per attempt
- **The three digests have defined inputs.** `sha256({"hypothesis": …})`, `sha256({"root_cause": …})`, `sha256({"attempt_id", "work_state", "evidence"})`, with the label and `**` markers excluded and nothing else normalised. Two traps are named because both were already fallen into here: `lineage.model.sha256` **already applies `canonical_json`**, so the previous guide's published formula double-encoded and reproduced nothing — the values were right, the printed recipe was one call away from correct, which is worse than vague because it looks executable; and **`case_ids` is deliberately not digested**, because folding the case set in hands a narrowed retry a fresh digest for an unchanged strategy, which is exactly the bypass `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` exists to prevent. A worked example is pinned by a test that recomputes it *from the document*
- **`case_ids` on an integration is the exact union of its attached attempts' case scopes**, stated beside `integration_recorded` with its ordering consequence: compute the union first, then write the receipt, because the receipt is registered from finalized bytes and one authored from a guess states a scope its own event contradicts, permanently. The rule was enforced by `_apply_integration` (`INTEGRATION_CASE_SCOPE_MISMATCH`) and stated nowhere; `INTEGRATION_CASE_SCOPE_MISMATCH` had **zero test coverage** before this release
- **Carrying a finding forward means writing a row in the receiving artifact's findings table** — not prose. `ingest-findings` reads only `{type, severity, location, problem}`; a paraphrase changes the fingerprint and opens a different case, and a verbatim copy under a different producer admits as `related` rather than the original. The implementation report gained the `## Findings` table it never had (the contract's source-kind row had been promising one), plus a collect-process-findings step before finalization in both `start-impl` and `impl-guide`, because the report is immutable the moment `register-artifact` digests it
- **The planning run has a route for what it observes.** `impl-guide` emits only a `guide`, which cannot open cases — correctly, since a plan states intent nobody observed against code — so a defect the planning run demonstrates by executing the pipeline had nowhere to go. It now hands its process findings to a named observing run in findings-table structure. The rejected alternative is recorded with its reason: a new observing artifact type would put a run that writes no code into `CASE_OPENING_ARTIFACT_TYPES`, and that boundary is the one this contract cannot afford to blur. `CASE_OPENING_ARTIFACT_TYPES` is unchanged and pinned by an equality test
- **Cross-file deferrals have a named shape, and it is a timing rule.** `allowed_transitions["implemented"]` is empty, so an attempt closes at its **progress event** — before any integration exists, which is earlier than the review's own finding claimed. A leftover found at merge time is therefore applied then and recorded against the attempt that raised it (no extra attempt); only a leftover found after `implemented` needs a deferral attempt with its own hypothesis. Ordering: merge → apply deferrals → progress → integrate. The agent-prompt template and workstream-report format gained the owned-file handover and `Required sentences for files I do not own:` line that path reads its input from

### Fixed

- **`ingest-findings` worked at exactly one frontier, which defeated the purpose of the command.** It admitted a registered report's findings only while that report's own ref set still equalled `current_refs`, and every pipeline step moves the head. `ingest_findings` and `_apply_observation` now share `ref_set_is_current_or_carried_forward`, which composes the existing `heads_carried_into` walk with the current-head test — one implementation, because two copies of this rule is how the contradiction it repairs got in. `revert`, `rollback` and `override` still stop the walk. **The card's stated safety property was wrong and a pre-existing test caught it:** pure carry-forward is too broad, since a `merge` carries work forward whether or not it landed a fix, so a report written before a fix could reopen the case that fix closed. A carried-forward observation whose case is already `verified_resolved` stays refused — that condition is the whole difference between "the head moved for unrelated reasons" and "the head moved because this stopped being true". A standalone `observation_recorded` relaxes identically, deliberately: one gate, three routes, one claim
- **`_apply_observation` and `CASE_OPENING_ARTIFACT_TYPES` disagreed about which runs observe code.** The first admitted only `review` and `verification`; the second includes `implementation_report`. An implementation report could open a case through one path and never through the other — which made the flagship case of the release unreachable. Collapsed into `OBSERVING_RUN_TYPES`; `OBSERVATION_REQUIRES_REVIEW_OR_VERIFY_RUN` renamed to `OBSERVATION_REQUIRES_OBSERVING_RUN` to match its sibling
- **A run's last snapshot preceded its last in-scope write, in the skill that records heads.** `start-impl` snapshotted inside the per-round merge protocol while `Update CLAUDE.md (mandatory)`, the version bump and `CHANGELOG.md` all came afterwards — all three inside the audited tree — so followed literally the run left a recorded head describing a tree that no longer existed and the next skill opened on `STALE_CODE_HEAD`. The rule is now stated with its file list, and the steps are ordered so it holds by construction rather than by care
- **The merge protocol had two unstated preconditions, and the second is worse.** `git cherry-pick` refuses when the working tree is dirty **on the paths a pick touches** (verified empirically; dirt elsewhere is fine), and the offered file-copy fallback has no three-way merge — it is now marked lossy at its point of use. The second: worktree agents branch from committed `HEAD`, so **untracked files are invisible to them**, which routinely means the guide and source report the agent was told to read. `git ls-files --error-unmatch {path}` is the check
- **Agent worktrees are created from a stale base at a measured 6-in-7 rate.** Not "can be" — six of seven worktrees this release arrived 24 commits behind, across three rounds and three declared bases, and every agent caught it only because the expected base was in its prompt. The prompt template now carries the base and the agent verifies it before writing; the orchestrator runs `git merge-base --is-ancestor` before each pick with an explicit do-not-pick failure branch. Recovery is stated non-destructively first (`git merge --ff-only`, then `git checkout`) because `git reset --hard` is refused in this harness and discards silently
- **The stale-tag sweep asked whether a commit was on `main` when the question was whether the work landed.** Cherry-pick mints new hashes, so `git merge-base --is-ancestor {tag} main` returns NO for a perfectly merged tag and NO for an abandoned one — it cannot discriminate at all. Measured on every tag this release: `ancestor-of-main=no`, `patch-on-main=yes`. Replaced with `git cherry main {tag}` (`-` merged, `+` not), verified across ff-merge, partial multi-commit pick, and amended-pick cases, with the amended case's false-alarm-in-the-safe-direction disclosed rather than hidden. The two opposite uses of `--is-ancestor` in the skill are now cross-referenced to each other
- **`start-impl` step 8 still told the reader to hand-parse `.review-lineage/v4/events`** for prior attempt history, rebuilding by eye a projection `project-cases` already materializes — including an ordering rule a reconciliation breaks. Replaced, with the three answers that are *not* history distinguished: `attempt_count: 0` (silent, correct), `MISSING_REF:case` (wrong ID), missing ledger (graphless root)
- **The implementation report's Lineage block held one attempt, one ref triple and one integration proof**, so a multi-round run had no expressible structure. Now repeatable per attempt, per integration, and per movement record — the last kept even at `none`, because a template that only fits the run that wrote it is the defect
- **Agents were told to confirm the lineage `lint` returns `complete`** in a worktree where the ledger is absent or a stale copy — a check that reports success having verified nothing. The prompt template now refuses every graph command by name while keeping `lineage/*.py` source reading available, and disambiguates the project *linter* from the graph `lint`
- **The quality feedback loop mandated coverage, a latency target and profiling with nothing detecting the available tier**, so an orchestrator on a repository with no tooling hand-wrote a do-not-invent-one paragraph into every agent prompt — seven of them this release. Detected once in `BEFORE YOU START` in a fixed four-gate shape and interpolated into the template
- **Guide filenames composed out of the source's filename**, so each planning generation carried all its ancestors: a chained source produced a 131-character name containing `impl-guide` twice and two artifact IDs. `{subject-slug}-{artifact_id}.md` — 50 characters for the same case. Existing guides are not renamed; they are registered at their paths. The same composition defect in `references/goal-loop.md` is fixed too
- **`impl-guide` asked the operator to pass the guide's own content digest**, a value the guide cannot contain because it is the digest of its own bytes. It comes from the `artifact_registered` event, and the skill now prints it after registering. Two sites, not one — the retrieval-header template asked for it as well, and the previous guide silently dropped that field because it was impossible to fill
- **`--expected-heads` is accepted wherever `--expect` is**, on `append`, `register-artifact`, `record-integration` and `impl-verify-record`. Every contract sentence, request field and error string says `expected_graph_heads`; only the CLI flag was ever spelled differently. Both spellings work, the same value twice is accepted, and two different values are `CONFLICTING_EXPECTED_HEADS` rather than a silent pick

## [1.16.0] - 2026-07-27

### Added

- **Partial-bootstrap ingress — every graph-touching skill can start the graph from what it already holds.** `verification_report` (`impl-verify`), `implementation_report` (`start-impl`), `delta_review` (`redo-code-review`) and `session_note` (`session-wrap-up`) are now admissible roots through the same atomic `ingest-review` receipt, each with its producer scheme fixed in the reference so rule 2 of the partial start is satisfied rather than improvised. A guide stays inadmissible — it states intent nobody observed against code — and a review, including a scoped one, produces an ordinary full root with no marker. `session-wrap-up` joins the procedure as the tenth graph-touching skill, narrowest of them: it admits, never plans, and opens a case only when the document it admits has a findings table. A source without one is legal and opens nothing — it registers identity, run, artifact and the exact tree, so the next skill starts from a base
- **`bootstrap` marker and the warning it produces.** The ingress request carries `{"source_kind", "reason"}`, both required, and may declare it **only at `GENESIS`** (`BOOTSTRAP_FLAG_REQUIRES_GENESIS`): it describes how a graph started, and a later re-review restating the root's provenance would make the warning worthless. `lint` and every `resolve` flow then return `ROOT_BOOTSTRAPPED_FROM_PARTIAL_SOURCE:<source_kind>` as a warning — `complete` stays `complete`, nothing is blocked, and every skill surfaces it in one line with the recommendation to run a full review. It reaches all ten skills because they already share the linter and resolver, so no skill implements its own check. `ROOT_BOOTSTRAP_SOURCE_KINDS` is closed; the marker is never cleared, because a full review performed later does not retroactively make the root a full one
- The motivating gap, stated once because it is the failure mode this release removes: the routing preflight promised a cheap admission and could not deliver one for the state that produces it most often. `impl-verify` observes code by running it, so its findings are the strongest evidence a repository holds; but where there is no attempt to verify — work done outside the pipeline, or a graphless repository being admitted — `verification_recorded` is closed, and rule 2 of the partial start ("producer keys come from that report type's own ingress section") had no section to point at. The gap read as a prohibition, so the only route left was commissioning an audit to re-derive findings that had already been measured on real hardware: exactly the expensive admission the preflight says "will simply be routed around". `ingest_review` never type-checked the authoring skill — `producer` is a caller-supplied string and the artifact is typed `review` by the ingest itself — so the fix is a fixed producer scheme, not new code. Producer key is `<artifact_id>:finding-<n>`, scoped by artifact because a row number is stable only inside one immutable document; the fingerprint normalizes `{type, severity, location, problem}` and deliberately excludes every measured number, so a case survives a re-measurement that changes the number but not the defect. Admissible rows are the findings table only — a per-card verdict is a statement about a plan, not an observation. The ingress opens cases and closes none: a defect the same report calls fixed still opens `open`, because the fix has no attempt and the graph has no record of receiving it. Cost stated where it is paid: debt nobody wrote into a findings table gets no case, and needs a re-review on the now-existing graph rather than a second root

- **`ingest-findings` — a report registered on an existing graph can open cases from its findings table.** `impl-guide/SKILL.md` has always said "otherwise open a new case", and nothing implemented it: the contract allowed the flow "planning run + new guide artifact only", `_case_gate` refused every case it did not already hold (`MISSING_REF:case`), and no command existed to open one. So a defect measured by *running* the tree had no route into the graph unless it happened to arrive at `GENESIS`, and `/impl-guide` was handed a source report it could read and could not plan. The authority was never the skill's to begin with: it belongs to the artifact that observed the code, which is exactly what `### Partial-bootstrap ingress` already decided — it was only gated to the moment the graph started. One atomic `findings_observed` event now admits an already-registered artifact's findings at any frontier, through the same `_prepare_case_operations` the review ingress uses, so the dedup, `match` verdict and related-case rules stay in one place. `CASE_OPENING_ARTIFACT_TYPES` is closed to `review`, `verification_report` and `implementation_report`; a `guide` is refused by name because a card states intent nobody observed against code, and `merged_review` because it is presentation over observations whose cases already exist. Admission is idempotent — an observation is identified by `(artifact_id, producer_key)`, so re-admitting returns `FINDINGS_ALREADY_ADMITTED` and appends nothing, while a report that gained rows admits exactly the new ones. The event joins `PROVENANCE_EVENT_WRITERS`, so the generic `append` refuses it

### Fixed

- **`STALE_CODE_HEAD` covered two states with opposite remedies and told the caller which one it was in.** The graph's head being behind the tree (record a movement) and the caller's stated ref being behind the graph's head (correct the request, append nothing) produced the identical opaque error, while the neighbouring `STALE_GRAPH_HEAD` has always returned `actual_graph_heads` and is self-correcting. Following the movement carve-out in the second state snapshots a tree that already equals `current_refs` and appends an identity movement — `expected_head_set` equal to `result_ref_set` — which the model accepts, so an append-only ledger keeps a record that code moved when it did not. The resolver now returns `expected_ref_set` and `actual_ref_set` on every `STALE_CODE_HEAD`, and the movement section lists the second state explicitly with "compare a fresh snapshot against `actual_ref_set` before concluding the code moved"
- **An attempt integrated in round N became permanently unverifiable the moment round N+1 moved the head.** `impl-verify` accepted an attempt only when the verified ref equalled its own integration result — but `/start-impl` integrates per round and each integration names only that round's attempts, so the two rules contradicted each other for every multi-round run. Neither is wrong alone; the composition is, and nothing tested the composition: the only two-integration test in the suite verified *between* rounds, never after. Demonstrated on this repository's own ledger — `evt_round23_integration` named three of seven attempts, so four attempts and the four cases only they cover could not be verified at all. The graph was already recording the answer: every move is `expected_head_set → result_ref_set`, so the resolver now walks those edges backwards from the verified ref and accepts an attempt whose integration result is any head reached that way. **No new event, no supplementary integration, no re-binding ceremony** — this reads evidence the ledger held and the resolver ignored. `revert`, `rollback` and `override` do not carry work forward, so the traversal stops there and still returns `VERIFY_REF_ATTEMPT_MISMATCH`
- **A bare directory name in the snapshot exclusions matched only at the repository root, so `__pycache__` was inert everywhere it actually occurs.** `_is_excluded` compared by path prefix, and Python writes bytecode inside each package — `lineage/__pycache__`, `tests/__pycache__` — never at the root. Consequence, measured rather than reasoned: the audited head `sha256:0178023d…` is 134 files of which **26 are `.pyc`**, so the recorded head moved whenever anyone ran the tests under a different interpreter or runner, and `verify-snapshot` failed against it after a single `pytest` run. A head that moves without the source moving is not a head. An entry without a separator is now a directory *kind* and is excluded at any depth; one with a separator stays a single location, so `docs/audits` still cannot swallow an unrelated `src/audits/`. `.pytest_cache` and `.claude/worktrees` join the defaults — the second closes the recorded issue where `/start-impl`'s own worktree isolation put four nested repository copies into its own integration snapshot (738 entries against a true 128). The test that should have caught this created `__pycache__` at the repository root, the one place it never appears, and passed; it now writes bytecode into two packages and asserts the whole default set
- **The recommendation now reaches the two flows that own their own preflight.** It was attached inside `resolve_graph`, but `resolve` routes `root-review` and `merge-reviews` to root-aware preflights in `lineage/ingress.py` that never reach that function — so `flow: root-review` on a partial root returned `complete` with an empty `warnings` list. That silently skipped `extended-code-review`, `product-review`, `ux-review`, `conversion-review` and `merge-reviews`: the only skills that can *cure* a partial root by running the review the marker recommends were the ones never told to. Attachment moved to `resolve`, the public entry, so all three routes share one point and `lint` is no longer the sole carrier — which mattered because `lint` runs at postflight, after the review has already been commissioned
- **Every skill now actually surfaces it.** Obtaining the warning and showing it to the operator are different obligations, and only the second can be dropped silently: the shared linter and resolver delivered it to all ten skills, but nine of ten `SKILL.md` files carried no instruction to print it. One identical sentence added to each, pinned per skill by `test_every_graph_touching_skill_surfaces_the_partial_root_recommendation` in the same shape as the `STALE_CODE_HEAD` carve-out assertion — the coverage pattern this repository already relies on, and whose absence is what let the gap ship

## [1.15.0] - 2026-07-27

First implementation round executed against the lineage graph itself. All
thirteen v3 cases carried zero attempts across two audits; each now carries
exactly one, at `work_state: implemented` and `evidence_state: unverified`.
**No case is closed** — `/impl-verify` has not run, and implemented is not fixed.

### Added

- **A dedicated writer per provenance-establishing event.** The generic `append` refused exactly one event type, `verification_recorded`, so everything else that makes something outside the log authoritative inside it — a repository identity, finalized bytes, a working tree's state — was hand-writable through the public CLI with no external proof. That was not theoretical: the v3 movement record was written that way. `append` now emits ordinary lifecycle records only and refuses seven types by name with `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:<type>:<command>`. The criterion is stated, not just encoded — an event is provenance-establishing when it imports an outside fact **and** there is a check on that fact the graph provably cannot run, because projection sees only events. New `record-integration` writer re-reads the integration receipt's raw bytes immediately before the code head moves; `init` now requires `--confirm-standalone-init` [IMPL-6]
- **`project-cases`, the graph's only read path for per-case history** — one read-only command that unblocked four documented dead ends at once. The graph recorded attempts per case, the earliest observation and the last ingress `match` verdict; nothing projected any of them back out, so `impl-verify`'s `Attempts` column, the first-observed column in three delta reports (IMPL-18 of the previous guide was dropped for exactly this) and the saved-report `Match` verdict were all unfillable, leaving the banned carry-forward as the only option. Absence is stated rather than omitted: a case with no attempts reports `attempt_count: 0` and `NO_ATTEMPT_RECORDED`, never a missing key, and because ingest is atomic a missing verdict is never `new`. Ordering comes from topological order, not list position — the two agree until parallel parents are joined [IMPL-11]
- `lineage/locator.py` — one canonical document-locator parser, and locator *binding*: at ingress a `document_ref`'s repo key must be a registered `repo_key` in the admitted set and its revision must equal that repository's admitted head. Syntax checking alone let an artifact be recorded at a revision it does not live at [IMPL-4]
- `tests/test_lineage_v4_routing_contract.py` — the routing preflight (~130 lines wired by name into nine skills, 1.14.0's headline change) and the out-of-pipeline movement route had **zero** coverage, while much smaller statements were pinned by exact strings. Now: the routing table's states with a row-count guard, the movement section by name with its one-head/several-heads/other-stale distinction, all nine skills asserted from a hardcoded tuple cross-checked against the reference's own list, and an anti-restatement check. Plus an end-to-end attemptless movement: lagging refs → `stale` → movement → refs advance → preflight `complete` → **no case outcome changed and no attempt created** [IMPL-12, IMPL-13]

### Changed

- Review ingress carries the preflight-validated frontier through to the CAS append instead of re-reading heads, on both the root and merge paths. An event landing between the two reads was silently accepted; it now returns `stale`. `StaleGraphHead` is caught ahead of `GraphError`, so a CAS failure reports as `stale` rather than `invalid` [IMPL-1]
- Root initialization and review ingest are one admission: case operations are prepared and dry-run against the graph the bootstrap *would* produce, so a rejected ingress leaves `GENESIS` with zero event files. Previously `init_ledger` ran first and a malformed finding list returned `appended: false` while bootstrap events stayed on disk — a state no legal sequence produces, which then trapped the next root review. An empty-but-valid finding list is now explicitly legal: it registers the run, artifact and exact ref examined, opens no case, and grants no planning authority [IMPL-2]
- `expected_graph_heads` has no default at any entry point. Both the ingress signature and the CLI fallback invented `GENESIS` for a caller who stated nothing, while the preflight beside them demanded it explicitly [IMPL-3]
- Merge re-reads and re-digests each source report's raw bytes immediately before ingest, via a required `source_file` per receipt. It previously compared a declared digest to a recorded one — two claims about bytes, neither of them the bytes. A source file absent from the checkout is `unavailable` with no opt-out [IMPL-5]
- Snapshot exclusions **union** with `DEFAULT_EXCLUSIONS` instead of replacing them, and `__pycache__` joins the defaults. Every documented review flow passes `--exclude docs/audits`, so every one of them was silently dropping the `.git` and `.review-lineage` protection [IMPL-9]
- One executable artifact finalization order, stated once in `references/lineage-v4.md` and quoted by all three pipeline skills: *preflight complete → finalize the bytes → record the run → register those exact bytes on the frontier the run left → append the events that resolve the artifact → lint → postflight resolve*. The three skills had drifted into three mutually inconsistent orders and `impl-guide`'s could not execute at all — it registered the artifact before the run it resolves. `impl-verify` now binds its verification report's raw bytes, the one artifact type that never did. `ingest-review` is explicitly exempt: it is atomic [IMPL-10]
- An integration's `case_ids` may be empty exactly when `attempt_ids` is empty. A movement record repairs nothing, so forcing it to name a case contradicted the contract's own warning against attributing a target ref to an unrelated fix [IMPL-7]

### Fixed

- Snapshot manifest write is atomic (temp + replace) and its failures return the CLI's structured status with the documented exit code instead of a traceback. The `mkdir` moved inside the guarded block, where a target whose parent is a file previously escaped uncaught [IMPL-8]

## [1.14.0] - 2026-07-27

### Added

- **A route for code that moved outside the pipeline**, which was the routing preflight's largest remaining hole and the one an ordinary session hits first. A review *pins* the head it audited and never advances it, and `current_refs` moves only on repository registration, integration or reconciliation (`_apply_repository`, `_apply_repository_component`, `_apply_integration` and `_apply_reconciliation`, now in `lineage/projection_handlers.py`) — so a hand edit, a directly executed guide or a merged branch leaves the graph behind the working tree, and then every flow fails closed on `STALE_CODE_HEAD`: `redo-code-review`, re-review ingress, `_apply_attempt_started` and `_apply_observation`. It presents as a deadlock — review needs a current head, the head needs an integration, the integration needs an attempt, and the attempt needs the head that is already gone. It is not one: what is missing is the record, not the permission. `references/lineage-v4.md` gains `### Out-of-pipeline code movement`, an attemptless `manual_hotfix` that moves the ref and asserts nothing else, plus the routing-table row that reaches it and the test that separates it from the two states sharing its error code — more than one graph head is reconciliation, and any other `stale` is still a stop. All nine graph-touching skills carve out exactly this one result; every other `stale` stays BLOCKED, and the movement record grants no work, evidence, closure or release state

- **A named routing preflight** in `references/lineage-v4.md`, invoked by name — never restated — from all nine graph-touching skills. It answers one question: is this invocation standing on the base its flow requires, and if not, what is the one action that creates it? The default on a missing base is to **bootstrap from the entry point and build up**, then return and do what was originally asked on a real base. Previously every skill refused correctly and then printed nothing about what to do instead, so a session in a fresh repo improvised
- **A partial start from what the invocation already has**, so entering mid-pipeline is cheap instead of ceremonial. Admission is not analysis: the graph needs a verified snapshot, a finalized artifact and that artifact's findings projected to fingerprints — none of which requires a freshly commissioned audit, because a report already sitting in `docs/audits/` satisfies all three. So `impl-guide` ingests the report it was handed, `start-impl` and `impl-verify` resolve the guide's source report and ingest that, and a new review is commissioned **only** when no report exists anywhere — scoped to the area the request touches, never a reflexive full audit. Ingesting a report the operator already has needs no confirmation; commissioning a new review still does. Four rules keep it honest: the report authors the findings and the pipeline skill is only the trigger, projection uses the producing skill's documented producer-key rule, the artifact must be finalized and unmodified, and **a guide is never case authority** — a guide with no report beneath it gets the scoped review rather than minting cases from cards nobody observed against code. Without this the routing was a signpost pointing at a mountain: every real task routed around the graph, which is why the ledger in this repo held reviews and, after several cycles, zero attempts
- **Per-skill prerequisite chains**, so bootstrapping is mechanical rather than improvised — `impl-verify` ← an attempt ← `start-impl` ← a guide ← `impl-guide` ← cases ← a root review. The chains end at a snapshot to show where authority comes from, not to hand an agent a step to run: every root review captures and verifies its own snapshot inside its ingress
- **An anti-helpfulness rule, stated with its evidence**: no skill runs `init`, `snapshot` or any graph write on its own initiative to prepare ground for a review. A root review initializes the graph itself, atomically, inside its ingest (`lineage/ingress.py:304-313`), so pre-initializing breaks the exact review it was meant to help. The rule is the protection — the error codes are only what it looks like once it is already broken
- **Graphless mode is now defined rather than undefined** — but as a declined-route exception, reachable only after the operator has been shown the bootstrap route and refused it, and stating its cost where it is entered: no cases, no closure, not an input to planning. `start-impl` gains an explicit `### Graphless root run`, closing a contradiction where its INPUT admitted a graphless root while its preflight declared the same state BLOCKED. `impl-verify` is recorded as having no graphless destination at all, because it is the only closure gate
- **The one state that cannot be routed** — a greenfield repo with nothing to review — is named explicitly and points at `/kickstart`
- `references/lineage-v4.md` gains `## What "V4" versions`: the number versions this continuity contract and its on-disk event format, nothing else. It is not the toolkit semver, not a report `v{N}`, and there was never a lineage V1, V2 or V3 — the `4` names an internal design generation, not a migration ladder. It also disambiguates the `V3` inside the same document, which is the brain-memory session-note contract
- `references/memory-schema.md` gains a session-note contract block naming `session_contract`, `AI/Sessions/__manifest.md` and `schema_version`, and stating the non-relationship to the lineage graph's format version
- extended-code-review's findings table gains a `Match` column (`new` / `exact` / `related` / `regression`) sourced only from the ingress receipt's `case_mapping`; impl-verify's case-outcome table gains an attempts count and a 3-attempt scoping escalation; start-impl's agent briefing gains a known-dead-ends block naming `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`; `references/goal-loop.md` gains a case-exhaustion stop branch, so a single migrating case can no longer run to the iteration cap while the weighted count keeps falling

### Changed

- **Prose no longer uses `V4` as the name of the mechanism.** The thing has a descriptive name — the **review lineage graph** — and roughly 150 occurrences across 17 files now use it. `v4` stays untouched wherever it is a format version or an identifier: the `.review-lineage/v4/` path, the `lineage-v4.md` / `lineage-v4.py` filenames, `v4_*` code identifiers, the dated `v4-pre-hardening-2026-07` profile and `tests/fixtures/v4/`. The four `## REVIEW INGRESS` headings in the review producers were renamed together with the contract assertion that pinned them (`tests/test_lineage_v4_code_product_contract.py`), so the sweep left no mechanism-sense heading behind
- The version-display rule in all 16 skills now states whose file `version.txt` is — the toolkit's own, never a signal about the target project, its maturity or its graph — and reports a failed resolution once instead of skipping silently
- `start-impl`'s preflight heading and opening sentence now name the flow they govern (continuations), matching `impl-guide`. No BLOCKED branch was weakened
- `start-impl` uses `git tag -f` at both save points and sweeps stale `impl-save/*` tags before agents launch, reporting what it cleared; a tag is trustworthy only when the sweep ran

### Fixed

- `references/lineage-v4.md` told agents an additional attempt must differ by `hypothesis_id`, `hypothesis_digest` **or** `root_cause_digest`. The guard compares only the two digests and never `hypothesis_id` (`_apply_attempt_started`, now in `lineage/projection_handlers.py`), so a fresh ID over an unchanged hypothesis was still refused — the document sent agents into a loop of rejected retries
- The anti-helpfulness rule's load-bearing citation was inverted: `ROOT_REVIEW_EXPECTS_EXISTING_GRAPH` (`lineage/ingress.py:188-190`) fires only while heads *are* `GENESIS`, so it cannot be what a premature `init` trips — that path returns `STALE_GRAPH_HEAD` or `PROJECT_MISMATCH`. Corrected, with the honest caveat that a review recomputing its expected heads raises nothing at all
- `impl-verify`'s quality-scope fallback named a `pre-impl commit SHA` field no skill has ever written and a report glob that matches every run with no rule for choosing among them; it now resolves through the attempt's `base_ref_set` and the report identified by the attempt under verification, and says so explicitly when neither is available
- `AGENTS.md`'s skills table omitted `legal-review` while the same file claimed 16 skills and discussed it by name
- extended-code-review's report template carried an unbracketed instruction inside the fenced RESPONSE FORMAT block, which would have been copied verbatim into every delivered audit
- Two cross-references in `references/lineage-v4.md` pointed at the `## V3 vault receipt boundary` heading after it gained a clarifying suffix

### Notes

- Deferred findings that need a code change are recorded in CLAUDE.md Known Issues rather than improvised here: the delta reports' first-observed column has no source in `case_mapping`, the ingress `Match` verdict cannot reach a *saved* report because the artifact is hashed before the mapping is returned, `merge-reviews` drops `Match` at the merge boundary, and `legal-review` / `vault-review` are review skills that are not graph nodes

## [1.13.0] - 2026-07-26

### Added

- **`/legal-review`** — a new skill owning everything regulatory: 24 areas across consumer commercial practices, price and money, the contract, data and consent, and access and platform rules, for EU and CEE markets. Its deliverable is deliberately **not a verdict** — an AI compliance ruling is worse than none because it gets relied on — so every finding is `observed behaviour → named instrument → a question answerable yes or no`, and the report ends in two lists rather than one ranked table: engineering work that can ship this week, and a one-page set of questions for a lawyer. Findings carry `Exposure` (blocking / material / minor, defined as *what would be asked for*) and `Confidence` (`settled` / `transposition-dependent` / `open`), where `open` demotes severity and `transposition-dependent` deliberately does not. It builds a jurisdiction matrix before the first check, because the same page is lawful in one market and not in another and a finding without a market cannot be fixed or argued. Hard bans: fine maxima (they rank by the least likely outcome), invented articles or act names, drafting publishable legal copy, roadmap instruments as rows, contacting a regulator, and any recommendation whose effect is to destroy evidence. Its delta mode re-checks the **law** as well as the product — a finding can move from `open` to `settled` without the product changing at all
- conversion-review gains an **artifact-maturity axis** — LIVE / STAGING / PROTOTYPE — orthogonal to the existing evidence mode, decided by signals rather than by asking (order persistence, payment integration, real tracking, seeded data, static host, a README describing a redesign). PROTOTYPE mode changes the question from *where does money leak* to *which decisions this design has already made will cost money once built*: Cluster A produces no findings, the mandatory walkthrough set is replaced, scaffolding is declared out of scope in the header, and an absence is a finding only where the design's own thesis requires it. Everything else becomes a `HAND-nn` **handoff gap** in its own table, capped at medium so decisions cannot outrank defects
- conversion-review gains a mandatory **"What this design gets right"** section in PROTOTYPE mode, placed before the findings and copied verbatim into Funnel Invariants to Protect — the most expensive failure of a design review is a deliberate, correct decision being quietly removed during the build because nobody recorded that it was deliberate
- conversion-review PRIORITIZATION gains **funnel-position monotonicity** as the ranking basis when reach is assumed: everyone at the payment step passed the results page, so within a Class an earlier step outranks a later one by construction. The report names the ordering basis it actually used in the header
- merge-reviews gains an **Open counsel questions** section and a **Design decisions to settle** section, so the three deliberately non-actionable outputs in the toolkit (legal side-notes, counsel questions, handoff gaps) survive the merge without being carded

### Changed

- **conversion-review no longer scores regulatory exposure at all.** `LEGAL:blocking` / `LEGAL:material` are gone from the Tier column, from the severity mapping, from the ordering rule and from the report format, and the `[REGULATORY]` evidence tag is removed — an instrument establishes what is permitted, never what something costs. Regulatory observations now leave as **legal side-notes**: no ID, no severity, no rank, no card, explicitly non-blocking, handed to `/legal-review`. The reason is mechanical rather than philosophical: a citation is the cheapest finding the skill can produce (no traffic data, no reach, no money mechanism), so while it competed with conversion it won every run that lacked analytics access, which is most of them. The area *checks* stayed — a fake counter, a bundled consent, an unbacked reference price and a badge over a mixed policy all cost real money — but each now argues its own money mechanism instead of leaning on "and it's also illegal". Legal survives in one place only, and correctly: as a veto on what may be recommended
- conversion-review area 10 no longer counts the **search bar as chrome**. That single classification inverted the finding on every travel, marketplace and configurator entry page — the hero search *is* the funnel's first micro-conversion — while the same area two bullets later already said "where the next step needs data the user has not given, that input is the CTA". The rule that produced a number was winning over the rule that produced a judgement. Classification is now by the step's **next micro-conversion**, not by the component's name (a search bar on a results page is chrome; the same component on the entry page is the CTA), and every fold measurement is preceded by one written line per step naming what that fold is supposed to buy. The "one item above the fold is a P0 finding" absolute is scoped to steps whose next micro-conversion is opening an offer
- conversion-review evidence tags now attach to **two claims, not one**: the observation and the mechanism, written `observation/mechanism`. A `[HYPOTHESIS]` mechanism caps the row at medium and forces `TEST`/`INVESTIGATE` however precise the measurement is — a measured number lending its credibility to a guessed consequence was ranking as if both halves were evidenced
- conversion-review's pre-publish self-check now **re-derives every severity cell and re-sorts the table** rather than re-reading them, and rejects any row containing an instrument, article, regulator or compliance argument
- merge-reviews auto-detects five report types instead of four, keeps legal-review's `Severity` verbatim (re-deriving it from `Exposure` would promote exactly the rows demoted on purpose), collects only its `FIX` / `FIX+COUNSEL` rows, and refuses to card anything a source report marked non-actionable
- ux-review and product-review boundaries updated: consent *lawfulness* moves from conversion-review to legal-review while consent *clarity* and the consent-click *budget* stay where they were, and a capability the law requires to exist is legal-review's rather than a product gap
## [1.12.2] - 2026-07-26

### Added

- A read-only `legacy-detached-verify-preflight` for an explicitly selected guide after a verified archive → fresh-root cutover. It binds the current snapshot, active fresh-root event digests, archive receipt/event bytes, historical document locator, raw guide digest, and Git blob before allowing a Markdown-only code/DoD/test assessment.

### Fixed

- `/impl-verify` no longer leaves a correctly rebootstraped repository unable to answer whether a byte-pinned historical guide matches current code. The fallback appends no V4 event, never sets `verified_resolved`, and cannot become planning or implementation authority.

## [1.12.1] - 2026-07-26

### Fixed

- Codex and Claude Code now have an explicit direct-local V3 receipt boundary: a configured `AI/Sessions/` vault write never waits for OpenClaw, `openclaw_memory`, an admission slot, or bot-host availability. The portable pointer/hooks and the OpenClaw workspace policy distinguish that receipt from the bot's content pipeline.
- Added an offline local-only bootstrap/receipt regression test covering `--skip-mcp`, both hooks, a valid V3 session note, and the read-only session linter without SSH or OpenClaw.

## [1.12.0] - 2026-07-26

### Added

- A fail-closed legacy V4 bootstrap protocol for the recognized pre-hardening integration/progress schema: read-only admission, pinned raw-byte event inventory, explicit confirmation, durable recovery journal, byte-preserving archive, archive-only receipt, and a clean snapshot-based active root.
- CLI commands and offline cutover/recovery tests for legacy preflight, bootstrap, archive verification, interrupted activation, stale inventory, tampering, and a subsequent real root-review ingress.

### Changed

- `start-impl`, `impl-verify`, `impl-guide`, `redo-code-review`, `merge-reviews`, and the four root-review producers now distinguish a schema-incompatible legacy ledger from a normal continuation. They block it, never retrofit integration proof or reuse its guide/attempt, and direct operators to archive → fresh root → fresh review.

### Fixed

- A project that used the earlier V4 writer no longer remains permanently stranded after a hardening upgrade, while ordinary `lint` and `resolve` stay strict and no legacy state can acquire new V4 authority.

## [1.11.0] - 2026-07-26

### Added

- V4 review-lineage: a dependency-free, repo-local, content-addressed append-only event graph under `.review-lineage/v4/events/`. It models immutable artifacts and runs separately from stable cases, per-artifact observations, and many-to-many repair attempts; it deliberately has no report-level lineage root or mutable registry.
- Shared Python resolver/linter and offline fixtures for immutable refs, graph integrity, optimistic CAS/reconciliation, split/merge/duplicate cases, legacy roots, retries with a new hypothesis/RCA, parallel heads, reverts, multi-case attempts, and the V1 → fix → V2 → fix → V3 recurrence path (report revisions, not lineage generations).
- `references/lineage-v4.md`, the single contract for V4 storage, state axes, commands, graph receipts, multi-repository ref sets, and skill preflight/postflight behavior.

### Changed

- `impl-guide`, `start-impl`, `impl-verify`, `redo-code-review`, `session-wrap-up`, and `/goal` now require exact project/artifact/run/case/attempt references for continued flows. Directory ordering, semantic search, symbolic refs, `latest`, and `artifact://docs/...` handles cannot authorize continuity.
- Guides, implementation reports, verification reports, audit revisions, and goal documents now receive immutable artifact IDs/digests rather than overwriting an earlier run. Only `impl-verify` may emit `verified_resolved`; implemented, verified, merged, deployed, live-verified, accepted-risk, deferred, reverted, and regressed remain distinct facts.
- V3 brain-memory receipts may point to a V4 graph frontier and proof boundary, but never copy event graphs or reports into `AI/` and never change the existing bounded MCP/SSH setup.

### Fixed

- V4 root ingress now has deterministic snapshot/final-byte admission, and review producers can emit detached receipts without treating a graphless bootstrap artifact as continuation authority.
- `merge-reviews` now uses explicit source artifact ID/digest/run/ref receipts and an atomic presentation-only `review_merged` event. It preserves every source observation and canonical case ID, rejects `latest` selection/tampering/stale refs, and never mutates case or verification state.
- Subset attempts, proof-bound integration, mixed partial verification, retry provenance, regression, and single-head recovery are covered by offline E2E fixtures; only the dedicated `impl-verify` writer can close a case.

## [1.10.0] - 2026-07-24

### Added

- brain-memory session contract v3: each new durable record carries a compact semantic summary, explicit record and delivery state, separate input sources / outputs / role-labelled proof, and an implementation provenance table. This makes a plan, an implementation, a test result and a deployment distinct both to humans and semantic retrieval.
- `retrieval-eval.py` and `doctor.sh --retrieval-quality`: a read-only regression check drives the exact Codex `openclaw_memory` configuration, verifies index health and evaluates non-obvious history/learning queries against an external local fixture. Persistent results live in XDG state, never in the indexed vault.
- The canonical `openclaw_memory` bridge can opt in only to final `docs/impl-guides` and `docs/audits`, returning opaque `artifact://docs/...` handles that remain bounded at search and read time. Its setup migrates only exact older managed commands, and retrieval evaluation now proves a direct implementation-report hit rather than preserving it as a known gap.

### Changed

- brain-memory hooks, global pointers and operator guidance now ask for delivery evidence and an explicit live/deployment boundary; semantic MCP guidance targets the canonical shared `main` index.
- Session-quality validation understands the declared V2/V3 contract (brain-memory session notes, unrelated to lineage V4) and an explicit cutover, so append-only historical notes are not falsely rejected by requirements introduced later.
- brain-memory now distinguishes a small `AI/` cross-agent index from an optional, narrow semantic corpus of final impl reports/audits. It prohibits redirecting OpenClaw's high-churn execution memory or copying report bodies into `AI/`.
- Canonical retrieval fetches extra candidates before gateway filtering so builtin OpenClaw worker-memory hits cannot needlessly consume the bounded shared result set; strict index-level exclusion remains an explicit verified-QMD migration.

### Fixed

- A session that links a report or a worktree without an immutable ref can no longer pass the V3 implementation-quality contract as if it proved a delivered change.

## [1.9.0] - 2026-07-20

### Added

- ux-review gains area 18, **Self-Explanation & First-Run Budget**: an onboarding flow may exist, but its only legitimate jobs are consent, permissions, authentication and configuration the app cannot run without — every screen that teaches a *feature* is a finding against the UI location that failed to explain itself. Includes a step census (`necessary N / teaching M`), an amnesia test (a capability reachable only through a tour, a once-fired tooltip or documentation is critical), a source grep for first-run flags and tour libraries as the product's own admission that a control is not self-evident, terminology comprehensible without a glossary, no gesture or shortcut as the only path, safe exploration, entry blockers, and consent/permission/login judged as experience rather than as lawfulness
- ux-review gains a **FIRST-RUN PASS** that runs before the documentation is read: a walk to the product's primary outcome consulting nothing, with a consult log whose every row is a finding naming the screen and where the answer belongs in the UI — plus optional delegation to a subagent given the URL and nothing else, and repeat walks having skipped the first run and having declined every optional consent
- ux-review gains the **Screen Job Map**, derived by the skill itself from the live product, routes and copy: what the user came to each screen to do, the action that resolves it, and the information they need ranked. It is the referent for areas 1, 15 and 18 — without it "is the most important content on top" cannot fail, because the reviewer infers importance from what the layout already emphasises
- ux-review gains a **delta mode** (no `redo-` sibling, matching conversion-review): stable `UX-nn` IDs matched by ID + (Screen, Route), statuses Fixed / Improved / Persists / Worsened / Regression / New / Removed with screen, a change dashboard, and a mandatory re-run of the first-run pass — the check most likely to regress silently when a team "fixes" a confusing screen by adding a coach-mark to it
- ux-review area 8 rewritten as **Non-Ideal States & Recovery**: a state vocabulary enumerated from source before it is looked at (unauthenticated, permission denied, expired, conflict, quota, unavailable, maintenance, client too old, offline, 5xx, timeout), the rule that a persistent condition is never a toast and that its surface must clear itself, stale-data labelling, optimistic-write rollback and offline queueing, concurrent-edit disclosure, and a silent-failure sweep of console and network for failures with no user-visible surface at all

### Changed

- merge-reviews auto-detects all four report types (code, product, ux, conversion) instead of two. It uses the `Severity` column ux-review and conversion-review already computed rather than re-deriving it — and explicitly does not map conversion-review's `Tier` as if it were a product-review priority, which would have demoted a `P0` Blocker to medium. It honours the `[also CR-n]` and EAA-re-prioritisation markers the source reports emit, checks the seven known overlap zones by name, keeps stable finding IDs so a later delta run can trace the outcome, carries conversion-review's per-finding card-type and guardrail contract into the merged Problem cell, and records a disagreement between two reviews instead of resolving it
- session-wrap-up gains Phase 3c: where a brain-memory vault is configured on the machine, it distils the session's durable results, routes each to its canonical note (working agreement / owner profile / environment / current state / procedure) and appends one session record per the vault's own contract. It skips silently when no vault is configured, never auto-summarizes a transcript into the vault, and never treats a single observation as a preference
- ux-review now reviews the running app **and its source**, fenced by a guard clause — *a finding whose fix changes nothing a user can perceive is not your finding; never open code to look for problems, only to name the cause of one you have already seen*
- ux-review PREPARATION is split into Part A (only enough to launch the app) and Part B (everything else, after the first-run pass), because the previous ordering required reading the README and the code first and so made the self-explanation check structurally impossible
- ux-review evidence hierarchy inverted: computed values are the default for anything measurable (type, spacing, colour, contrast, touch targets, chrome height) and screenshots are reserved for what only the eye can settle — the largest context saving available without dropping a check, and the reason findings now carry numbers. Capture coverage is rule-shaped with no invented numeric cap, and every skip lands in NOT CHECKED
- ux-review report format gains `ID`, `Location` and `Root cause` columns, "Viewports actually captured" replacing a metadata line that printed all three viewports as tested regardless of what the run reached, a NOT CHECKED blind-spot list, a prerequisite rule naming what the harness cannot do (no screen reader, no real gestures, no throttling), a stop-line permission question, a notes file for crash survival, and UX Invariants to Protect
- ux-review Known Issues rule gains RESOLVED — previously only ADD was defined, so the list could never shrink
- ux-review gains area 1 attention and space bullets (ranking comparison against the job map, competing-primary count, chrome-versus-content share, ballast, badge inflation with what sets and clears it, progressive disclosure, shared-layout root cause reported once), localisation integrity in area 14, overlay operability in area 11, input-token dump and draft safety in area 6, component state completeness in area 12, loading-state coverage verified in source in area 9, and repeated-task interaction cost in area 15

### Fixed

- **Cross-skill ownership.** product-review no longer claims empty states, loading states, responsiveness and in-app onboarding in its UI-applications list — four whole ux-review areas it structurally cannot verify, since it never runs the application — and its duplicate error-message bullet is rescoped to the surfaces ux-review cannot see (CLI output, API error bodies, SDK exceptions, logs the user reads), so a headless project does not silently lose the check; its confirmation, progress and pain-point bullets are narrowed to the capability question only code can answer, with interaction cost in non-visual interfaces explicitly staying here
- **Contradiction between ux-review and conversion-review on exit points**, the one case where the two skills instructed the implementer to do opposite things on the same control: ux-review's concern is restated as *entrapment* (cancel reachable, Escape works, no scroll lock, no undismissable overlay) and conversion-review states that its exit-inventory rule never asks for the removal of a cancel or abandon affordance
- **conversion-review's boundary claim that ux-review owns hierarchy "as aesthetics"** was false against ux-review's own content and is rewritten on both sides; its location test ("blocks a named funnel step") is replaced by a question test (does the finding carry a named money mechanism), because on a shop nearly every screen is a funnel step and the old test authorised every UX check inside conversion-review
- **Contradiction on error-message shape** between the shared code-review checklist (embed input, operation and state) and ux-review (blame-free, no jargon): the checklist now states it governs the log message, and that a log string leaking into the UI is a ux-review finding
- Duplicated required/optional labelling, inline-validation craft, input-token dump, general i18n catalogue integrity, information density and overlay mechanics moved out of conversion-review to ux-review, each leaving behind only its money-bearing residue; login split by path — purchase path to conversion-review, everywhere else to ux-review
- Client-side failure reporting (uncaught exceptions, unhandled rejections, error boundaries, delivery to a crash-reporting tool) added to the shared code-review checklist, which was server-shaped only; an automated accessibility gate added to its tier-3 quality tooling, scoped to projects with a UI and mirrored into `references/quality-feedback-loop.md`, which is the declared single source of truth for the tiers
- ux-review de-duplicates against an existing code-review report in `docs/audits/`, marking shared root causes `[also CR-{n}]` so `/impl-guide` does not generate two cards for one fix
- ux-review's WCAG large-text threshold was wrong since the skill was written — it read "18px+ or 14px+ bold" where the standard defines 18pt (24px) and 14pt bold (18.66px). Computed styles report px, so the old wording passed text in the 18-24px band at 3:1 that SC 1.4.3 requires to reach 4.5:1
- ux-review's overlay bullet demanded that no overlay trap focus or lock scroll, which would have filed a critical finding against every conformant modal dialog and recommended an accessibility regression as the fix — modal and non-modal overlays are now separated, and the finding is a trap with no exit or a scroll lock surviving dismissal
- ux-review referenced `preview_inspect`, a browser tool that does not exist in any toolset; measurements now name `javascript_tool` with `getComputedStyle` / `getBoundingClientRect`

## [1.8.0] - 2026-07-20

### Added

- `conversion-review` — e-commerce conversion audit of a running product across 28 areas: funnel instrumentation, conversion truth and behavioural-data granularity, marketing-automation capability (behavioural profiles, triggers, recommendations, campaign velocity), consent architecture and consent-click burden, entry intent, search and dead ends, speed, viewport economics and attention hierarchy, decision support, offer and price integrity, trust and dark patterns, forward momentum (preselection, smart defaults, prefill of known data, interaction cost), checkout, payment methods and authorization, promo and reference-price integrity, purchase-path accessibility, AOV levers, the pre-conversion ladder for users who will not buy today, post-purchase surface, the post-conversion lifecycle (unpaid-order recovery, order-state communication, the wait before fulfilment, second charges, supplier-initiated changes) and marketplace supply. Findings are tiered P0 (purchase/booking) → P1 (AOV, acceptance rate, opt-ins, retention) with a LEGAL tier that is never traded off against conversion
- conversion-review derives the KPI tree itself before the audit — P0 event, micro-conversions and ranked P1 KPIs read off the live product, the order model, the tracking configuration and the money model — and reports a disagreement between what the code optimises and what the business says as a finding in its own right
- conversion-review ranks findings by a printed lexicographic rule over ordinal facts instead of a composite ICE/PIE score, forbids invented uplift percentages (quantify the leak, never the fix), and tags every row with a single evidence type; running it a second time auto-detects the previous report and produces a delta instead of requiring a separate `redo-` skill

### Changed

- README and CLAUDE.md skill counts, pipeline diagram, report-path table and Project Intelligence updated for 15 skills

## [1.7.0] - 2026-07-19

### Added

- brain-memory now requires conscious `distil → route → record` handling for new qualifying session notes: direct preferences, stable facts, live decisions, environment facts and reusable lessons each have an explicit canonical destination or a documented session-only reason
- `doctor.sh --session-quality` is an opt-in, read-only linter for the v2 session contract; it leaves historical append-only notes untouched and can enforce the contract only after an explicit cutoff

### Changed

- Codex, Claude Code and global managed memory prompts now name preferences, durable facts and useful failures, require routing before a session note, and explicitly retain the no-auto-transcript safety boundary
- managed SessionStart hook scripts advance to v2; reinstall safely upgrades existing v1 scripts while uninstall continues to recognise both owned versions

## [1.6.1] - 2026-07-18

### Fixed

- brain-memory SessionStart hooks and managed global pointers now treat `openclaw_memory` as optional, so a `--skip-mcp` installation directs agents to the local vault instead of implying a live semantic-search connection
- session-writing guidance now distinguishes event time from record time and supports portable artifact identifiers plus explicit supersession links
- Claude's start hook now recognizes only the vault itself or its descendants and always emits absolute `AI/` paths from within nested vault directories

## [1.6.0] - 2026-07-18

### Added

- brain-memory skill (14th skill): shared Obsidian `AI/` operational memory for Codex, Claude Code and OpenClaw, including owner/context recall, semantic MCP search guidance, append-only session notes and durable working-agreement updates
- portable `brain-memory/setup/` bootstrap for a second machine: explicit local vault path, dry-run-first installation, XDG-local config, idempotent marked hook/pointer merging, `doctor.sh`, safe rollback and a paste-ready Polish Codex prompt
- support for global skill symlinks in both `~/.claude/skills/` and `~/.codex/skills/`

### Security

- MCP bootstrap requires exact SSH arguments with strict host-key checking, preserves conflicting existing configuration and reports host-key/network state independently from local vault access
- session persistence remains conscious and append-only; no untrusted Claude transcript is automatically given broad write access
- installer leaves symlinks owned by another location untouched

## [1.5.0] - 2026-07-10

### Added

- vault-review skill — 20-area quality audit of an AI-agent-populated Obsidian vault (13th skill): notes, facts, intelligence, and artifacts, with root-cause tracing to the bot's config files ([BOT]/[CONTENT]/[HUMAN]/[MIXED] finding classes), a Bot Repair Guide + Cleanup Plan + Development Proposals in the report, vault read-only safety protocol (fs-watcher awareness, no sensitive data in reports, backup-first cleanups), and cross-repo output (report saved in the bot workspace's docs/audits/, e.g. OpenClaw's `~/.openclaw/workspace`)

## [1.4.0] - 2026-06-02

### Added

- impl-guide `--goal` mode: emits a handoff package for Claude Code's built-in `/goal` command — a stable goal-doc with goal-level business acceptance criteria plus a paste-ready completion condition — so the implement → verify → re-plan loop (start-impl → impl-verify → business-verify → impl-guide) runs autonomously until a verifiable end state or a guardrail stop
- `references/goal-loop.md`: single source of truth for the `/goal` handoff package — goal-doc template, condition-string template, the verifiable-condition requirement, guardrail rationale (max 5 iterations, stall window 2, regression/integrity guards), and the inline business-verify step

## [1.3.0] - 2026-04-08

### Added

- Per-card model routing: impl-guide assigns `Model: opus` or `Model: sonnet` to each card based on complexity/scope criteria. start-impl reads the field and passes it to Agent tool's `model` parameter, enabling mixed-model workstreams

## [1.2.0] - 2026-04-08

### Added

- ux-review skill — 17-area visual UX audit with screenshots (12th skill)
- start-impl worktree isolation with tag anchoring (`impl-save/{letter}`) to prevent branch loss on worktree cleanup
- Worktree merge protocol: orchestrator validation, cherry-pick conflict handling, mandatory round-level commits, timeout/crash recovery
- impl-guide auto-detects latest report in `docs/audits/` when no path argument given

### Fixed

- session-wrap-up version check no longer skips silently — always asks user about bump when code-changing commits exist
- review-areas area 11 changelog check now verifies latest entry matches current manifest version (bump without changelog = medium finding)

## [1.1.0] - 2026-04-05

### Added

- Toolkit versioning: `version.txt` as single source of truth (semver)
- `CHANGELOG.md` with Keep a Changelog format
- Version display in all 11 skills (report metadata or chat header)
- Changelog generation in session-wrap-up, kickstart, and start-impl on version bump
- Changelog awareness in review area 11 and CLAUDE.md template
- Versioning section in README.md

## [1.0.0] - 2026-04-05

### Added

- 11 skills forming review-driven development pipeline: kickstart, learn-project, extended-code-review, redo-code-review, latest-changes-review, product-review, merge-reviews, impl-guide, start-impl, impl-verify, session-wrap-up
- Shared references system (7 files: claude-md-template, review-areas, memory-schema, suggested-updates-template, post-report-apply, quality-feedback-loop, baseline-allowlist)
- Bidirectional context management across CLAUDE.md, docs/, and memory layers
- 24 review areas (17 core + 7 LLM/agentic)
- Parallel agent execution for code reviews and implementation on large projects
- Install/uninstall scripts with idempotent symlink management
