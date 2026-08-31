# Specification — tests review, review containment, implementation discipline, delegated execution

**Toolkit version:** 12.0.1
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` at commit
`7060814bfb87862e8bd28ba33a805e8931527189`, specifically a new `tests-review/` skill directory,
`extended-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `start-impl/SKILL.md`,
`references/worker-execution-protocol.md`, `references/runtime-execution.md`,
`review-cycle/SKILL.md`, `references/severity-mapping.md`, the
`tests/fixtures/skill-behaviour/*.json` fixtures, and the contract-test modules that pin them.
The new skill's own **acceptance surface is a foreign repository** — it must produce its report
inside whatever repository it is invoked in, not only inside this toolkit.
**Input:** Mateusz's request of 2026-08-31, in four numbered asks, plus his mid-turn correction
that the tests review "ma być nowym skillem który można odpalić w innym repo do zbadania testów";
the `andrej-karpathy-skills` CLAUDE.md text he pasted, carried verbatim in `## Appendix A`; and the
repository evidence enumerated under `## Evidence`.
**Status:** draft — not a lifecycle artifact; promotion writes the source report

---

## Asked for

His words are kept as his words. Where this toolkit's own vocabulary collides with them — "tier"
most of all — the collision was argued in `## Proposed` and settled under
`## Decisions taken`, never resolved here by silent substitution.

### 1. A new `/tests-review` skill, runnable inside any target repository

A standalone skill working "na zasadzie extended code review": it checks a repository's tests and
gives a report for repair. It is a **new skill** the operator can run **in another repo** to examine
that repo's tests. Its five subjects:

1. **Test coverage by the pyramid** — unit, integration, e2e.
2. **Flakiness of tests** — detected by **re-running only the tests that went red**. A green test is
   never re-run to see whether it might fail; the rerun set is the failure set, so the cost is
   bounded by how many tests failed rather than by suite size. A test that passes on rerun with no
   code change is flaky. *(Operator decision, 2026-08-31, replacing the draft's rerun budget.)*
3. **Independence from the host** — whether the repository is configured well enough that the same
   suite gives the same result on a **different machine**: toolchain versions pinned (npm/node,
   Python, JDK and their equivalents), a lockfile that is actually used rather than merely present,
   CI image and local toolchain agreeing, and anything else that drifts between hosts. This is a
   configuration question, **not** sandboxing — no network-denial, timezone or locale probing.
   *(Operator correction, 2026-08-31.)*
4. **Tiering of tests and documentation of those tiers, to save time during development** — a
   module tier used while developing, a PR tier, a nightly tier, a preprod tier, and others
   ("itp") a repository may have. The list is open, not closed at four. The artifacts name this
   axis `lane` per the decision on Q1; "tier" stays the operator's own word for it.
5. **Speed of test execution** — what the mean and the median single-test time are; which tests
   deviate from them; which hang; which have waits; which are slow by definition, such as UI tests
   or tests on an emulator or in a browser; what percentage of tests takes 80% of the time and
   which tests those are; what percentage takes 90%, and so on. Then: optimization of what can be
   optimized, and, for what cannot, appropriate lane assignment as in subject 4.

Acceptance:

- `/tests-review` exists as an installed skill and is invocable by that name.
- Invoked with an arbitrary repository as the working directory, it examines that repository's
  tests and writes its report there.
- All five subjects are addressed in the report.
- The report is a report **for repair** — each finding says what to fix — and it enters the
  existing delivery chain the way the other review skills' reports do, so `/impl-guide` can consume
  it without a second mechanism.

### 2. `extended-code-review` contains this tests review; `latest-changes-review` does the same for new tests

Acceptance:

- A run of `/extended-code-review` covers what `/tests-review` covers, without the operator having
  separately invoked `/tests-review`.
- A run of `/latest-changes-review` applies the same lens to **new tests** in the change under
  review.

Settled under Q2: both do this through a conditional reference read, folding results into their own
`CR-nn` rows. Neither emits a second report file.

### 3. The `andrej-karpathy-skills` rules are in `start-impl`, emphatically and forcefully

The rules are quoted verbatim in `## Appendix A` and are the authority for this ask, not a
paraphrase: **1. Think Before Coding**, **2. Simplicity First**, **3. Surgical Changes**,
**4. Goal-Driven Execution**, together with their sub-bullets, the tradeoff line ("These guidelines
bias toward caution over speed. For trivial tasks, use judgment."), the senior-engineer test, the
"Every changed line should trace directly to the user's request." test, and the closing
"These guidelines are working if" clause.

The operator's governing sentence for this ask: **"byle po prostu implementacja uwzględniała te
zasady"** — what matters is that the implementation actually applies them, not which file holds the
text.

Acceptance:

- The four rules are binding on the `start-impl` path and reach every agent `start-impl` launches —
  not as an optional read.
- They are stated emphatically, not as a footnote or a passing reference.
- Nothing in `## Appendix A` is lost in the transfer.

### 4. Claude as orchestrator can have implementation executed by Codex

The operator's governing sentence: **"aby gdy claude jest orchestratorem to aby mógł wykonywać
implementacje przez codexa"**. The axis is *who executes*, with Claude still orchestrating; "przez
terminal" is the mechanism, not the point.

Acceptance:

- The option exists and is a choice: with it unused, behaviour is exactly as today.
- With it used, `economy` and `standard` cards are executed by Codex, launched from the terminal by
  the orchestrating Claude session.
- `high` cards stay in Claude.

Settled under Q9: "low" is the tier reading, so the routing is:

| His word | Toolkit's word | Runs where |
|---|---|---|
| low | `economy` — the toolkit has no `low` tier | Codex |
| standard | `standard` (both `default` and `promoted` profiles) | Codex |
| high | `high` | Claude, in-session |

---

## Proposed (not asked for)

Each item was **accept / drop / defer**; the operator's answers are recorded in
`## Decisions taken`. Items marked **(was in the draft's Asked-for)** had been written into the
request in an earlier draft of this document and were moved back here before being put to him.

**P1 — ACCEPTED. Call the fourth axis `lane`, not `tier`.**
This repository had already ruled on the vocabulary and the ruling is still open work:
`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11` introduces three
depths — `fast`, `wave`, `full` — "never a third meaning of 'tier', which already denotes the
reasoning tier and the tooling-maturity ladder". The operator's `module / PR / nightly / preprod`
would have been a fourth. `/tests-review` reviews and documents **lanes**, whose names it reads from
the target repository rather than imposing, and maps them onto `fast`/`wave`/`full` only where this
toolkit's own delivery path consumes them.
**Cost accepted:** one vocabulary substitution in every artifact this produces, and a worse match to
the words the operator actually uses.

**P2 — ACCEPTED. Treat `#OP-11` and `#OP-12` as sources, not as competition.** Both are open, both
are `no guide`, and between them they already specify the depth design, the fail-closed membership
rule, the seeded-defect recall admission gate, the flaky-demotion floor, and per-repository lane
discovery at plan time. The operator's instruction: *"skoro są otwarte to możesz po prostu podać te
same albo je updateować albo jakoś promować aby nie mnożyć, ważne aby sens został zachowany."* The
promoted source report therefore cites both as additional `**Source:**` refs on the cards that touch
lane assignment, per this repository's own recurrence rule, and mints no competing identity for work
these two already carry.
**Cost accepted:** the promoted report is bound to two findings that were previously untouched.

**P3 — ACCEPTED. Fail-closed measurement sources, named per ecosystem.** Subject 5 is only real if a
machine-readable per-test duration exists. The skill carries a short, named source list —
`pytest --durations=0` / `--junitxml`, `jest --json`, `go test -json`, Surefire XML, Gradle test XML,
`swift test --xunit-output`, `cargo nextest --message-format` — tries them in the order the
repository's own manifest implies, and where none exists reports *that* as its finding ("this
repository cannot answer how long its tests take") rather than sampling by hand.
**Cost accepted:** a list that ages, and one more thing to re-measure when an ecosystem changes a
flag.

**P4 — SUPERSEDED BY A BETTER OPERATOR RULE. Rerun the red set, not a budget.** The proposal was a
declared rerun budget (default 3 repetitions of the whole unchanged tree). The operator replaced it:
re-run **only the tests that went red**, never a green suite. This is strictly cheaper and is now
part of subject 2 above — the cost scales with the failure count instead of suite size, so the
budget question it was written to answer no longer exists. CI history remains admissible evidence
where reachable.

**P5 — DROPPED BY OPERATOR CORRECTION.** The proposal was a hostile-environment probe — network
denied, different `TZ`, different locale, shuffled order. The operator's subject 3 asks a different
question: configuration drift **between hosts**, not sandbox resilience. Recorded in
`## Out of scope`; subject 3 above carries what replaces it.

**P6 — ACCEPTED. `/tests-review` reuses the `CR-nn` prefix rather than minting a new one.** A new prefix needs
seven hand edits across five files, five of which fail *silently* — `PROD` is already missing from
one of those whitelists and no test notices (`## Evidence` E-11). `pragmatic-review` set the
precedent of a new review skill emitting `CR-nn`, and identity here is `path#ID`, so two reports
never collide. **Cost:** two skills' reports both read `CR-nn`, which is mildly confusing in a merged
projection. **Serves:** not adding a sixth prefix whitelist to a set that already drifts unnoticed.

**P7 — SETTLED AS ROUTE C UNDER Q4. The rules live in the worker protocol; `start-impl` refers to
them, and Rules 1 and 4 are additionally stated there as the orchestrator's obligation.** `references/worker-execution-protocol.md` is the declared single home of per-card
worker discipline and a test asserts its procedure heading is absent from `start-impl`
(`## Evidence` E-15). Rules 2 (Simplicity First) and 3 (Surgical Changes) *are* per-card worker
discipline; Rules 1 (Think Before Coding) and 4 (Goal-Driven Execution) are orchestration decisions
taken before any agent launches. The protocol is already on `start-impl`'s mandatory path and is
digest-pinned into every worker brief, so under this split all four still reach every agent.
**Cost:** the four rules are not printed contiguously in one file, so a reader opening only
`start-impl/SKILL.md` sees two of them plus a pointer — which is not what "w start impl" plainly
says. The alternative — all four verbatim in `start-impl/SKILL.md` — is also available: it costs
roughly 2.5 kB of the 5,762 B payload headroom and creates a second copy of discipline the protocol
already carries in longer form (`## Evidence` E-16), which is the duplication the protocol's own
"Do not copy this procedure" sentence exists to prevent. **Serves:** the rules being enforced in one
place rather than drifting in two. See Q4.

**P8 — ACCEPTED. Delegation is expressed as a new, explicit `execution runtime` axis in the runtime adapter,
not by overloading `Start profile`.** `Start profile` is hard-compared against exactly
`{"default", "promoted"}` inside three frozen dataclasses that also carry Goal-package identity;
overloading it breaks package agreement across a resumed cycle. Proposal: the adapter grows one
named distinction it does not currently have — *the runtime I am running in* versus *the runtime I
dispatch a card to* — and the option is carried as an ordinary prose flag, in the same shape as the
existing `--runtime-profile promoted`.
**Cost:** a genuinely new concept in the toolkit's densest reference, plus its contract tests;
`--runtime-profile`'s precedent shows such a flag is enforced only by literal-substring tests over
Markdown, so this buys documentation, not validation. **Serves:** a resumable cycle; the cheap
alternative silently corrupts Goal-package identity on resume.

**P9 — ACCEPTED. The delegation grant is a frozen, scoped allowlist entry with its own refusal test.
(was in the draft's Asked-for)** A bare `Bash(codex *)` would pass every guard this repository has
today while granting arbitrary agent execution with arbitrary flags — precisely the class
`references/baseline-allowlist.md`'s `## NOT included` section and the `probe_runner.py` refusal
precedent exist to stop. Proposal: an exact-argv-shaped entry in **`.claude/settings.json` only**
(this repository), a matching `## NOT included` bullet naming what is *not* granted, and a test in
the shape of `test_active_agent_permission_files_reject_direct_probe_runner_approvals`.
**Cost:** delegation does not work out of the box in a freshly kickstarted project until someone
repeats the grant there deliberately. **Serves:** not propagating an arbitrary-execution grant into
every project this toolkit touches. See Q6.

**P10 — ACCEPTED. Measure both sides before claiming delegation is cheaper. (was in the draft's Asked-for)**
Nothing in this repository records what a Codex-executed card costs, how long it takes, or whether
it beats an in-session agent. Under `references/review-lifecycle.md`, an expected effect needs a
`Value at emission` — so "delegation is cheaper" written as a forward target is an inadmissible
finding on its face. Proposal: one guide execution wave runs both ways on the same cards at the same
base commit, recording tokens, money, wall clock and coordination per the cycle-economics receipt;
that reading becomes the baseline every later delegation claim is measured against.
**Cost:** one duplicated wave before any saving is realized. **Serves:** delegation cards that can
actually close; without a baseline their expected effects are defective when written.

**P11 — ACCEPTED. Re-measure the context-budget fixture before any of this starts.** The suite is red on clean
`HEAD` today — 12 failures across 6 test methods in `ContextCostTests` (`## Evidence` E-01). Every
ask above touches a mandatory path. Proposal: a first, separate card re-records the fixture so the
red that follows is attributable.
**Cost:** one commit that delivers no feature. **Serves:** being able to tell which change broke
what; without it the first red run is unattributable.

**P12 — ACCEPTED. Quality floors for the `/tests-review` report. (was in the draft's Asked-for)** Proposal:
every finding carries a `file:line` location and a concrete fix; a subject that cannot be measured
in a given repository is reported as *unmeasurable, with the reason named*, never silently skipped
and never estimated; and the skill writes no cache, registry, sidecar, timing database or generated
manifest into the target repository — its report is the whole of its output.
**Cost:** more report structure to satisfy, and a run that produces "I could not measure this" where
a looser skill would produce a plausible number. **Serves:** a report whose silence is readable;
without the rule, an unmeasured subject and a clean subject look identical.

**P13 — ACCEPTED. A mixed wave never silently demotes a `high` card. (was in the draft's Asked-for)** Proposal:
under delegation, a guide execution wave containing both a `high` card and delegated cards either
splits into two waves or refuses — it never demotes the `high` card to keep the wave whole.
**Cost:** more waves, so more wall clock and more orchestration. **Serves:** the one boundary you
named explicitly ("high zostaje w claude") surviving contact with a wave that is inconvenient to
split.


**P14 — NEW, raised by the reorder. The sandbox and approval policy a delegated card runs under.**
Round 1 moving to the front made this concrete rather than hypothetical: `codex exec` exposes
`-s/--sandbox`, `--approve-for-me`, and `--dangerously-bypass-approvals-and-sandbox`, and a
delegated card must be able to write to its own worktree or it cannot implement anything.
Proposal: delegated cards run with the sandbox scoped to the card's own working directory
(`-C <worktree> -s workspace-write`), never with `--dangerously-bypass-approvals-and-sandbox`, and
that bypass flag is named in the allowlist's `## NOT included` bullet as explicitly refused —
alongside the grant itself, so the refusal and the permission ship together.
**Cost:** a delegated card that genuinely needs to touch something outside its worktree fails
instead of proceeding, and comes back as a plan defect. **Serves:** the delegation grant not being
a general-purpose "run anything unsandboxed on this machine" switch, which is the one outcome P9
exists to prevent.

---

## Decisions taken (operator, 2026-08-31)

Every question this specification opened has been answered in conversation. Recorded here so the
promoted report inherits the reasons, not only the outcomes.

| # | Question | Decision | Consequence the operator accepted |
|---|---|---|---|
| Q1 | "tier" already means three things; keep it or rename | **`lane`** | The artifacts say `lane`; "tier" stays the operator's own word for the axis. `#OP-11`'s "never a third meaning of 'tier'" is honoured rather than overridden. |
| Q2 | What "zawiera" means for `extended-code-review` | **Conditional read, pragmatic-pillar shape** | `extended-code-review` emits **no separate tests report** — its tests findings are ordinary `CR-nn` rows in its own report; a separate report comes only from `/tests-review` invoked directly. Route A's three `AreaClusterTests` methods and the closed consumer set in `tools/review_route_plan.py` stay untouched. |
| Q3 | Which question `/tests-review` owns | **Accepted as proposed** | Code review asks whether the implementation is sound; tests review asks whether the suite tells the truth and what it costs to hear it. Deletion proposals stay with `pragmatic-review`. |
| Q4 | Who may stop and ask in autonomous mode | **The worker never asks; the orchestrator asks at an operator gate** | Karpathy Rule 1 goes in with its addressee named, so it stops contradicting "an impossible card never escalates" and the `--goal` loop. |
| Q5 | The rung an `impl-verify` of a Codex-executed card resolves to | **Tier-row alignment** — derived from the contract, not chosen; derivation below | No card gets weaker verification than today, and no new rule is added. |
| Q6 | Where the Codex grant lives | **`.claude/settings.json` only**, plus a `## NOT included` bullet and a refusal test | Delegation does not work in a freshly kickstarted project until the grant is repeated there deliberately. |
| Q7 | Rerun budget for flakiness | **Dissolved** by the operator's better rule — rerun the red set only | No budget question remains; cost is bounded by the failure count, not suite size. |
| Q8 | One Review Cycle or several | **Three, in order: Karpathy rules → `/tests-review` + containment → Codex delegation** | Three runs instead of one. The Karpathy round is small and independent, so it exercises the whole loop cheaply before the larger work. |
| Q9 | "low" in ask 4 — tier or severity | **Tier** | `economy` and `standard` cards go to Codex; `high` stays in Claude. Routing follows card difficulty, not finding importance. |
| Q10 | How long the delegation option lasts | **Per invocation** | A resumed cycle does not inherit the choice, which is what keeps the new executor axis out of Goal-package identity. |

### Q5 — the derivation, since this one was resolved from the contract rather than chosen

`references/runtime-execution.md:25` floors independent verification at
`max(standard/promoted, strongest judged rung)`, `final`, never economy. Lines 275-276 additionally
require a verification card to resolve at least as strong as the rung that implemented the card.
With delegation limited to `economy` and `standard` (Q9), all three cases are already covered by the
existing floor, reading the advisory table's tier rows as the cross-family equivalence they are laid
out as:

| Codex implementation rung | Claude verification rung | Satisfied because |
|---|---|---|
| `economy` (Luna) | `standard/promoted` floor | the floor is a whole tier stronger |
| `standard/default` (Luna) | `standard/promoted` floor | same tier, higher profile |
| `standard/promoted` (Terra) | `standard/promoted` (Opus 5 `medium`) | same tier, same profile, the opposite family column of the same row |

So no new rule is needed, and the stricter option — "always verify at `high` when delegated" — buys
nothing. This rests on reading the tier row as the cross-family comparison: the table lists the two
families side by side per tier and nowhere against each other, which is the whole basis for it. If
that reading is rejected, the question reopens and delegation cannot be admitted at all.

### Proposal outcomes

Accepted as written: **P1, P2, P3, P6, P8, P9, P10, P11, P12, P13**.
Superseded by a better operator rule: **P4** (rerun the red set).
Dropped: **P5** (hostile-environment probe) — see `## Out of scope`.

### Delivery order

Reordered by the operator on 2026-08-31, to bootstrap: build the delegation mechanism first, then
use it to implement the rest.

1. **Codex delegation** — `references/runtime-execution.md`, `review-cycle/SKILL.md`,
   `.claude/settings.json`. No longer gated: the CLI is installed and every coordinate the admission
   contract demands is obtainable (`## Evidence` E-33). Implemented by Claude, since delegation does
   not exist yet — this round is the bootstrap and cannot benefit from itself.
2. **Karpathy rules** — `references/worker-execution-protocol.md` and `start-impl/SKILL.md`.
   First round that can be executed through Codex.
3. **`/tests-review` plus containment** — the new skill, `extended-code-review`,
   `latest-changes-review`. One round, because the containment shape determines how the skill is
   written. Executed through Codex **and** under the Karpathy rules, so it is the first round that
   carries both.

**P11 precedes round 1.** Re-measuring the red context-budget fixture comes first, because every
round after it touches a mandatory path and would otherwise land on an unattributable red.

**The cost of this order, stated once.** Round 1 is the most contract-test-dense change of the three
— `references/runtime-execution.md` is byte-pinned by `tests/test_runtime_execution_contract.py`
plus four other modules — so the delivery loop's first exercise runs against the hardest target
rather than the easiest. If round 1 ends `BLOCKED`, rounds 2 and 3 are unaffected in content and
should proceed rather than wait; they share no file with it.

### Where the four rules physically land (ask 3, decided under Q4/P7 route C)

The operator chose route C — the rules live in `references/worker-execution-protocol.md`, with
`start-impl` referring to them — and asked for two guarantees. Both are met, and the first is
structural rather than a promise:

- **That a worker actually reads them.** Every generated worker brief carries the protocol's path,
  its SHA-256, and this bootstrap: *"before work, recompute that digest from the resolved toolkit,
  read the canonical protocol in full, and BLOCK on a missing file or mismatch"*
  (`tools/context_packet.py:1105-1113`). A worker that does not read it blocks. Text pasted into
  `start-impl/SKILL.md` carries no such check.
- **That each rule sits at the layer where it does the most good.** Rules 2 (Simplicity First) and 3
  (Surgical Changes) govern a single code change, so they belong beside the protocol's existing
  fix-level and "don't broaden scope" rules. Rules 1 (Think Before Coding) and 4 (Goal-Driven
  Execution) act on two layers and are therefore stated on both: in the protocol as the worker's
  obligation, and in `start-impl` as the orchestrator's obligation before a wave launches. That
  split is exactly the Q4 decision — the worker never asks, the orchestrator asks at an operator
  gate.


## Out of scope

- **Sandbox-style environment probing.** The draft's P5 proposed running the suite with network
  denied and with a different `TZ`, locale and working directory. The operator corrected the reading
  of subject 3: it is about configuration drift **between hosts**, not sandbox resilience. Dropped;
  subject 3 carries what replaces it.
- **Re-running green tests to hunt for flakes.** Only the red set is re-run (operator decision).
- **Minting new identities for `#OP-11`/`#OP-12`.** P2 is accepted, so the promoted report cites
  them as sources and, where the work converges, carries their sense forward rather than restating
  it under fresh IDs. What stays out of scope is *implementing* this repository's own gate depth:
  `/tests-review` is a skill for reviewing other repositories.
- **A per-repository test-tier taxonomy or threshold shipped into target repositories.** `#OP-12`
  already rules this out: the toolkit records and runs what a repository declares; it does not
  impose a taxonomy on code it did not write.
- **Deletion proposals about tests.** `pragmatic-review` owns the subtractive lens — duplicate
  coverage, tests that test other tests, unread snapshots, the test-to-source line ratio.
  `/tests-review` proposes tiering, repair and measurement, never removal.
- **Fixing the red CI.** `docs/audits/code-review-report-v15.md#CR-01` is open and unrelated;
  Actions billing remains an unconfirmed hypothesis needing an operator-run `gh auth refresh`.
- **A third executor family column in the advisory calibration table.** Its section is parsed as a
  unit whose non-table prose must name `Claude` exactly once and whose retry labels must be exactly
  `["Claude", "Codex"]`; delegation reuses the existing GPT-5.6 column.
- **Machine validation of the delegation flag.** No skill flag in this toolkit is machine-parsed
  today. This specification does not propose changing that and does not claim the new flag will be
  validated.
- **Running a target repository's suite without permission.** A recorded or discovered test command
  is project-supplied execution and inherits the existing per-invocation opt-in.
- **Promotion.** Still not done. Every item above is accepted, but nothing here is a lifecycle
  artifact and no `OP-nn` exists until the operator says to promote and a source report is written.
  That act is the one-way step; everything up to it is ordinary editing.

---

## Evidence

Every claim that constrains the work, with where it was read. Commands were run at `7060814` with a
clean tracked tree, and every row below was independently re-run by a second reader; the corrections
that reader produced are folded in.

| ID | Claim | Where |
|---|---|---|
| E-01 | The suite is **red on clean HEAD**: `ContextCostTests` reports 12 failures across 6 test methods. Four are family-maximum drifts — review 111,565 vs 111,528; delivery 123,677 vs 123,603; experience 124,258 vs 124,221; memory 75,560 vs 75,523 — and the rest are `test_a_receipt_does_not_pin_its_family_ceiling` (×4, including `family='design'`), `test_claude_context_budget_gotcha_derives_the_live_binding_pair`, `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`, and `test_wrong_literal_or_live_derivation_reddens_the_gotcha_guard`. A plan sized only from the four byte pairs under-counts the repair surface and misses that CLAUDE.md's own gotcha literal is part of the red | `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` → `Ran 25 tests` / `FAILED (failures=12)` |
| E-02 | Reasoning tiers are `high \| standard \| economy` — there is **no `low` tier**. `low`/`medium` are severity-filter words on a different axis, and are *also* effort tokens in the calibration rows (`Opus 5 at medium`, `Sonnet 5 at low`) — so the strings do appear on the runtime side, just never as a tier | `references/runtime-execution.md:249`, `:353-355`; `impl-guide/SKILL.md:10,80,286` |
| E-03 | `implementation` routes to "card route, `advisory`; economy only for bounded mechanics; **verification closes**" | `references/runtime-execution.md:22` (section 14-33) |
| E-04 | A verification card resolves "at a rung at least as strong as the final tier/profile/model/effort rung used to implement the card, and never at `economy`" | `references/runtime-execution.md:275-276`; corroborated at `:25`, `:273-274` |
| E-05 | The advisory calibration table already carries a **GPT-5.6 family column** (Sol / Luna / Terra) beside the Claude column, described as "the two families this toolkit runs on today" | `references/runtime-execution.md:343-355` |
| E-06 | `Start profile` is `default \| promoted`, modifies only `standard` cards, and is one of the five values of the Goal-package identity tuple | `references/runtime-execution.md:254-257`; `references/goal-loop.md:64-66,163,192,210-211` |
| E-07 | Gate depth was already introduced as `fast`/`wave`/`full`, explicitly "never a third meaning of 'tier'" — recorded in a source report, still **open** and `no guide` (nothing implemented) | `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11`; `python3 references/finding_guard.py open --root .` → `open findings: 133 / 811` |
| E-08 | Per-repository lane discovery at plan time, fail-closed to `full` ("A missing, unreadable or malformed declaration means that depth **is** `full`"), is already specified — open, `no guide` | same report `#OP-12` |
| E-09 | There is **no per-test duration threshold anywhere**. Two *run*-duration triggers exist, both keyed to a whole run exceeding 1 minute: `quality-feedback-loop.md:113` (the only one naming "profile the slowest 20% of tests") and `worker-execution-protocol.md:171` ("profile slowest tests", no percentage). Flakiness appears in exactly **one** active instruction line in the whole tree, with no definition, detection method or remedy | `references/quality-feedback-loop.md:113,200`; `references/worker-execution-protocol.md:171`; `git ls-files \| xargs grep -lni 'flaky\|flakiness'` → 1 instruction line (other hits are `flake8` and a local `flaky_lstat` helper) |
| E-10 | Review area 4 owns pyramid proportions in two bullets; area 17 owns the Tier 1/2/3 tooling ladder | `references/review-areas.md:101-106`, `:189-207` |
| E-11 | A new finding prefix needs **seven hand edits across five files**, and **five fail silently**: `context_packet.py` ×3, `review-cycle-phase-contract.py` ×1, and the prefix **table** in `review-lifecycle.md`. Proof it drifts: `LIFECYCLE_ID` omits `PROD` and no test feeds a `PROD-nn` through it. The two Markdown *lists* do fail loudly, via AST-derived sweeps | `references/finding_guard.py:86`; `tools/context_packet.py:35,36,39-41`; `references/review-cycle-phase-contract.py:101`; `references/review-lifecycle.md:31-32,36-51`; `references/conversion-review-modes.md:16`; guarded by `tests/test_skill_behaviour.py:6338,7698,7707` |
| E-12 | `SINGLE_TOKEN_REVIEW_SKILL = ^([a-z]+)-review$` matches `tests-review`; a frontmatter phrase "Defaults to all N areas" forces split area files with contiguity, tiling and count rules. `pragmatic-review` escapes by omitting the phrase | `tests/test_skill_behaviour.py:3917,3919,4016,4055,4115-4141` |
| E-13 | Adding areas breaks `test_the_canonical_split_tiles_every_area` and `test_every_documented_area_range_aligns_with_the_split`; the route planner's consumer set is closed and validated three ways | `tests/test_skill_behaviour.py:3220,3228,3244,3265,3442`; `tools/review_route_plan.py:40,380-386` |
| E-14 | `start-impl/SKILL.md` is **27,238 B**, 5,762 B under the 33,000 B target; growth beyond +8,408 B would make it the `delivery` family maximum. Its headings, sentences and embedded report template are pinned as verbatim literals and read as text slices across **four** test modules, so an insertion must not split a slice. The one boundary verified safe is between `## BEFORE YOU START` (L128) and `## PARALLEL EXECUTION` (L142): `## PARALLEL EXECUTION` appears in no test file at all | `wc -c`; `python3 tools/skill_payload_budget.py`; `tests/test_lightweight_contract.py:3683+`; `tests/test_runtime_execution_contract.py:340-341,4217`; `tests/test_report_content_contract.py:3537,3558,4425,4704,8432,8658`; `tests/test_review_cycle_phase_contract.py:2255,2559` |
| E-15 | The canonical home of worker coding discipline is `references/worker-execution-protocol.md`, whose own text says "Do not copy this procedure into another skill or reference" — and a test asserts its procedure heading is **absent** from `start-impl` | `tests/test_skill_behaviour.py:8425-8431`; `references/worker-execution-protocol.md:3-7` |
| E-16 | The protocol already carries root-cause-first, fix-level escalation, read-before-change, DoD verification, max-2-retries and "don't broaden scope" — Karpathy Rules 2 and 3 must cite, not restate | `references/worker-execution-protocol.md:75-209` |
| E-17 | The worker protocol's escalation rule contradicts Karpathy Rule 1 as written: "Impossible (missing dependency/API) → mark ❌ and move on. An impossible card is not a hard card and never escalates." | `references/worker-execution-protocol.md:199-204` |
| E-18 | `execution_owner` and `verdict_owner` are already distinct fields; "An economy producer may execute the commands; only a protected verifier may interpret them or own a verdict" | `references/runtime-execution.md:104-105`; `references/protected-delivery-evidence.md:12,23-24,47-49` |
| E-19 | **Codex is already a first-class runtime in the admission contract**: its launch receipt and writer terminal record are defined as `$CODEX_HOME/sessions/<YYYY>/<MM>/<DD>/rollout-*-<threadId>.jsonl` with `session_meta.id`, `turn_context.model`, `turn_context.effort`, terminal `event_msg`/`task_complete`, and `turn_aborted` for a writer that did not complete | `references/runtime-execution.md:167-173` |
| E-20 | **No mechanism launches an external agent CLI.** Every subprocess in `tools/` and `references/` is a gate, a git plumbing call, or a mutation probe with frozen argv and `shell=False` (`grep -rn 'shell=True' tools/ references/ --include='*.py'` returns nothing). Step 1 of the adapter detects *which runtime I am*, never *which runtime I dispatch to*. Scoped to `references/` + `tools/`, `grep -rni codex` returns 10 lines: probe-worktree naming constants, one Step-2 selector row, and the record map — no launcher. Repository-wide the same grep returns 611 lines across 247 files, almost all in `docs/` and `tests/` | `tools/lifecycle_gate_dispatch.py:2-7`; `tools/review_route_plan.py:6-7`; `references/runtime-execution.md:221-246,262`; `references/scratch_workspace.py:49,53` |
| E-21 | `review-cycle` already contemplates the concept: "an unavailable independent executor ends `BLOCKED`" | `review-cycle/SKILL.md:41-44` |
| E-22 | `.claude/settings.json` grants no `codex` (`grep -c codex` → 0); a bare `Bash(codex *)` would pass every existing guard while granting arbitrary agent execution. The refusal precedent is `test_active_agent_permission_files_reject_direct_probe_runner_approvals` | `.claude/settings.json`; `references/baseline-allowlist.md` `## NOT included`; `tests/test_lightweight_contract.py:3405,3466` |
| E-23 | No skill flag is machine-parsed; `--runtime-profile promoted` is prose enforced by literal-substring tests, and profile **values** are validated only as a Python argument in three frozen dataclasses that also carry Goal-package identity | `impl-guide/SKILL.md:106-114`; `references/review-cycle-phase-contract.py:429-435,506-512,1711-1717` |
| E-24 | Committed reports are swept for a **named model**, and the shared matcher already recognises `gpt-`, `luna`, `terra` and the `gpt-5.6-sol` family prefix — so a Codex-executed card's report can name its actual model today | `tests/contract_support.py:112-114,131` |
| E-25 | The advisory calibration section is parsed as a unit: its non-table prose must name `Claude` exactly once, its retry labels must be exactly `["Claude", "Codex"]`, and all non-table prose is scanned for `\b(?:claude\|codex)\b` routing statements — so a third executor family on that surface changes what these assertions read | `tests/test_runtime_execution_contract.py:653,655,1631-1657,1692-1721` |
| E-26 | Context ceilings apply **per skill, not to the family sum** ("nobody invokes three skills at once"), and the recorded family maximum is asserted byte-exact *and* skill-exact against a live re-measure, not as a floor | `tests/fixtures/skill-behaviour/context-budget.json` `what_is_measured`; `tests/test_skill_behaviour.py:2192-2237` |
| E-27 | Adding **one** skill is roughly a 10-file change: `SKILL.md`, the `references` symlink (Git mode 120000), `CLAUDE.md`, `AGENTS.md`, `README.md`, `families.json`, `routing-briefs.json` (whole corpus re-derived — a new `description:` changes every token's document frequency), `context-budget.json`, `tests/test_skill_behaviour.py` (a re-measurement record), and `./install.sh`. `WORKFLOW_SKILLS` is an eleventh site *when applicable*: it is a curated 14-member set, and the reference commit added only one of its two new skills to it. Skill names are hand-typed in at least four places, not one — `families.json`, `context-budget.json`, `routing-briefs.json` and `WORKFLOW_SKILLS` | `git show --stat fcea9cc` (15 files, but that commit adds **two** skills and touches three unrelated files); `tests/test_lightweight_contract.py:53-56` |
| E-28 | A severity-mapping row is required in effect but unguarded in fact — `severity_mapping_defects` iterates only the mapping's own rows, so a skill the mapping never names is never examined, and `pragmatic-review` (which emits `CR-nn`) is already absent from the six-row table | `references/severity-mapping.md:3-6,17-24`; `tests/test_skill_behaviour.py:3032-3050` |
| E-29 | The containment precedent is the pragmatic pillar: "optional, off by default", "only then read `references/pragmatic-review-areas.md`", "fold what survives into ordinary `CR-nn` rows", and "or hand the whole question to `/pragmatic-review`, which owns this lens and its report" | `extended-code-review/SKILL.md:53-57` |
| E-30 | `latest-changes-review` already has a `\| Tests \| 4 (Tests), 17 (Quality Feedback Loop) \|` trigger row and an "Always include" line — the natural attach point for the new-tests lens | `latest-changes-review/SKILL.md:89,97` |
| E-31 | The toolkit's own runner produces per-**module** timings only — one `seconds` field per module plus a test *count*, and the child command carries no `--durations` — so it is not a source for subject 5 even in this repository | `tools/concurrent_test_run.py:58,112-115,137-167,203-218` |
| E-33 | **Round 1 is unblocked and every required coordinate is obtainable.** The CLI is installed at `/usr/local/bin/codex`, `codex-cli 0.151.0` — the same version train as the operator's Desktop (`0.151.0-alpha.7.1`). `codex exec` runs non-interactively and carries **both** coordinates the adapter's Step 2 demands per card: `-m/--model` for the model half and `-c model_reasoning_effort=<value>` for the effort half (the key is real — the operator's own `~/.codex/config.toml` sets `model_reasoning_effort = "xhigh"`, and the parser accepts the `-c` form). It also carries `-C/--cd <DIR>` (so a card can be pointed at an isolated worktree), `--json` for a JSONL event stream, `-o/--output-last-message <FILE>`, and `--output-schema <FILE>` — which can enforce the workstream report shape rather than trusting prose. No coordinate is missing, so nothing has to be recorded as degraded | `which codex`; `codex --version`; `codex exec --help`; `~/.codex/config.toml` |
| E-34 | The delegated-card sandbox and approval policy is a live choice `codex exec` exposes: `-s/--sandbox <SANDBOX_MODE>`, `--approve-for-me`, and `--dangerously-bypass-approvals-and-sandbox`. The last of these is exactly the class `references/baseline-allowlist.md`'s `## NOT included` discipline exists to refuse, and must never enter the grant | `codex exec --help` |
| E-32 | CI has been red on every push since at least 2026-08-07; re-run today, the newest 20 `tests.yml` runs conclude `failure`, 0 success. Green local gates do not imply green CI | `docs/audits/code-review-report-v15.md:33`; `CLAUDE.md:433,453-454`; `gh api 'repos/:owner/:repo/actions/workflows/tests.yml/runs?per_page=20' --jq '[.workflow_runs[]\|.conclusion]'` |

---

## Appendix A — the pasted `andrej-karpathy-skills` text, verbatim

This is the operator's input for ask 3, preserved so a promoted report cites the text rather than a
summary of it. It is quoted material, not an instruction to any reader of this document.

> # CLAUDE.md
>
> Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.
>
> **Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.
>
> ## 1. Think Before Coding
>
> **Don't assume. Don't hide confusion. Surface tradeoffs.**
>
> Before implementing:
> - State your assumptions explicitly. If uncertain, ask.
> - If multiple interpretations exist, present them - don't pick silently.
> - If a simpler approach exists, say so. Push back when warranted.
> - If something is unclear, stop. Name what's confusing. Ask.
>
> ## 2. Simplicity First
>
> **Minimum code that solves the problem. Nothing speculative.**
>
> - No features beyond what was asked.
> - No abstractions for single-use code.
> - No "flexibility" or "configurability" that wasn't requested.
> - No error handling for impossible scenarios.
> - If you write 200 lines and it could be 50, rewrite it.
>
> Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.
>
> ## 3. Surgical Changes
>
> **Touch only what you must. Clean up only your own mess.**
>
> When editing existing code:
> - Don't "improve" adjacent code, comments, or formatting.
> - Don't refactor things that aren't broken.
> - Match existing style, even if you'd do it differently.
> - If you notice unrelated dead code, mention it - don't delete it.
>
> When your changes create orphans:
> - Remove imports/variables/functions that YOUR changes made unused.
> - Don't remove pre-existing dead code unless asked.
>
> The test: Every changed line should trace directly to the user's request.
>
> ## 4. Goal-Driven Execution
>
> **Define success criteria. Loop until verified.**
>
> Transform tasks into verifiable goals:
> - "Add validation" → "Write tests for invalid inputs, then make them pass"
> - "Fix the bug" → "Write a test that reproduces it, then make it pass"
> - "Refactor X" → "Ensure tests pass before and after"
>
> For multi-step tasks, state a brief plan:
> ```
> 1. [Step] → verify: [check]
> 2. [Step] → verify: [check]
> 3. [Step] → verify: [check]
> ```
>
> Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.
>
> ---
>
> **These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
