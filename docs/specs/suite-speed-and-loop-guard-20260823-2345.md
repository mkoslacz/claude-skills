# Specification — suite speed, loop guard, and finishing the economics work

**Toolkit version:** 10.0.0
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills` at `1172a18`
**Input:** Operator request of 2026-08-23: *"daj prompt na poprawne dokończenie tego w nowej sesji
wraz z testowym pomiarem oszczędności i wdrożeniem co oszczędza i poprawieniem lub porzuceniem tego
co nie"*; *"Zawrzyj w skillach zabezpieczenie przed takim petleniem się jak codex to zrobił"*;
*"Dodaj również od razu w tym repo oraz aby skille egzekwowały to w repozytoriach na których
działają podział uruchamiania testów"* with the pasted T0–T4 feedback-cost model; *"sprofiluj te
testy bo już długo trwają i daj zasadę że flaky test od razu dajemy do minimum t2"*; *"Przygotuj to
do zrobienia zgodnie z flow review cycle, czyli przez odpowiednie dokumenty"*. Supplied reference:
the operator's tiering model (T0 changed/inner loop, T1 fast/core, T2 PR gate, T3 full regression,
T4 heavy; assignment by runtime, regression-catch probability, flakiness and blast radius rather
than by unit/integration naming; Google's small/medium/large flakiness data).
**Status:** draft — not a lifecycle artifact; promotion writes the source report

## What the measurement changed about this brief

Everything below is grounded in a per-test profile of all 1,750 tests plus targeted A/B
measurements. Three of those measurements overturned the assumptions this brief started with, and
the plan is shaped by the corrections rather than by the original hypotheses.

**The corpus sweeps are not the problem.** The earlier claim that 24.9% of the suite sits in
whole-corpus scans was a true accounting statement and a false causal one.
`tracked_markdown_records()` (`tests/contract_support.py:155-168`) is one `git ls-files` subprocess:
it opens no file, parses nothing, costs ~27 ms, and runs about 14 times across the whole suite —
0.4 s of 2,524 s. Most callers never see the corpus at all, because `active_instruction_markdown`
(`:186`) excludes `docs/` and `tests/` and narrows 824 tracked files to 82. Four of the seven named
modules cost 23.3 s between them. `tests/test_finding_guard.py` never calls the helper — the single
occurrence is a docstring — and its own corpus sweep was already memoized, banking 70.3 s. The
sweeps that remain are the deliberate one-home-per-rule policy CLAUDE.md prescribes, and a bounded
sample would miss exactly the defect they exist to catch. They stay.

**The dominant cost is not in the repository.** `/usr/bin/git` on this host is Apple's 118,864-byte
xcselect shim, which re-execs the real 7,620,848-byte binary at
`/Applications/Xcode.app/Contents/Developer/usr/bin/git`. Measured on a quiet machine, 25
interleaved iterations: **36.0 ms per call through the shim against 13.8 ms direct.** The suite
issues an estimated 10,000–20,000 git processes; measured per-module counts include 3,015 in
`test_scratch_workspace_contract`, 2,950 in `test_context_packet`, 2,787 in `test_node_gate_evidence`
and 1,165 in `test_finding_guard`. An end-to-end A/B over two git-heavy modules, both arms green
and zero repository lines changed, ran 338.76 s against 164.09 s. The git work itself is ~1 ms of
CPU per call; the rest is launch.

**Parallelism is available today and was proven, not estimated.** Six modules launched as six
concurrent processes: 604 tests, every module `rc=0` and `OK`, **338.7 s wall against 599.2 s of
published sequential time**. No shared mutable state blocked it and no correctness fix was needed.

Against those three, the tiered split the brief asked for is the smaller lever, and it carries a
risk the others do not: a depth that skips tests is itself an optimization, and shipping it as a
default on a cost measurement alone would repeat precisely the failure this cycle exists to repair.
It stays in the plan, sequenced last and gated on a recall measurement.

## Asked for

1. **Finish the economics work with a real measurement per mechanism, then enable, fix, or abandon
   each one.** Acceptance: every `candidate-*` route enumerated in shipped code is either the
   selected default or deleted together with the apparatus that existed to evaluate it; no third
   state survives the cycle. Measured dispositions to carry into the plan:
   - memoized Markdown reader — **abandon**: parser calls fall 2,248 → 1,798 (−20%) but parse CPU
     only 40.2 s → 38.1 s (−5.3%) while peak resident memory rises 40 MB → 110 MB (**+174%**);
   - role-aware staged gate — **fix, then enable**: the recorded "49.5% slower" reading is void; the
     real effect on one staged source report is 8 gates → 3, about −216 s per gate run;
   - compact transport — **fix the accounting first**: the verification arm is double-counted, so no
     valid paired reading exists yet;
   - grouped probes — **enable by selector**: a structurally valid `evidence_plan` selects grouped
     execution; the separate opt-in flag retires;
   - the three review routes — **enable with the payback guard** the other two already carry;
   - deterministic Node reuse — **abandon and delete** `tools/node_gate_evidence.py`.
2. **Delete the shadow apparatus that cannot admit anything.** `tools/optimization_shadow.py`
   (5,922 lines) has `PublicEvidenceDecision` with only `PRELIMINARY` and `BLOCKED` and a hardcoded
   `"admission_ready": False`; `tools/review_shadow_evidence.py` (698 lines) has no consumer in any
   `SKILL.md` or reference. Acceptance: both are gone with their test modules, and what remains of
   D2 is a comparator whose decision vocabulary literally contains `admitted`.
3. **Bring the mandatory per-invocation context back down.** Acceptance: no `ceiling_bytes` in
   `tests/fixtures/skill-behaviour/context-budget.json` rises during the cycle, and the `review` and
   `delivery` family maxima each fall materially from their HEAD values of 139,252 B and 149,190 B.
   The lever is moving `### V3 prospective B0 shadow contract` (21,451 B of the 53,754 B
   `references/runtime-execution.md`) off the mandatory path. Note the measured limit: even deleting
   that file entirely leaves `extended-code-review` at 87,247 B, so "return to the pre-round value"
   is not a reachable target and must not be written as one.
4. **A cost finding's expected effect must read a cost.** Acceptance: when a finding's own
   recommendation is to reduce a cost, its observable is a quantity in that cost's unit — seconds,
   bytes, call counts, peak resident bytes, command actions, tokens or money — and `Value at
   emission` is a number a run returned. All nineteen findings of the previous cycle were measured
   `achieved` against observables of the form "exit 1, class absent → exit 0, OK", which proves an
   artifact was written and nothing about cost.
5. **Put a safeguard into the skills against the looping Codex produced.** Acceptance: each named
   pathology has one normative rule with a falsifiable test and a reversible mutation that reddens
   it. The measured pathologies:
   - a whole-project review scoped to a commit 91 seconds old, emitting a finding whose `Location`
     names lines that same commit created (`22d41f0` 19:30:11 → `82e3771` 19:38:02 → `1172a18`
     19:50:07);
   - a 3,224-insertion commit across nine files with no source finding, no guide, no card and no
     report;
   - a verification blocking nine cards on a template field that did not exist when the report was
     written, the template gaining that field six hours later;
   - three `BLOCKED` terminations in 48 hours, each spawning a fresh package.
6. **Make the recurrence terminator that already exists actually fire.** Acceptance: no new counter
   and no new state store. `EnteringRefAccounting.prior_cycle_count` is currently written and never
   read — it appears at exactly four sites in `references/review-cycle-phase-contract.py`
   (declaration `:1070`, a `>= 0` validation `:1083`, a copy `:1170`, a render `:1625`) and
   `record_iteration` takes recurrence from the caller instead of deriving it. A committed green
   test pins the defect: a subject on its fifth cycle returns no handover.
7. **Split test execution by gate depth, in this repository.** Acceptance: three depths named
   `fast`, `wave` and `full` — never a third meaning of "tier", which already denotes the reasoning
   tier and the tooling-maturity ladder — assigned by measured runtime, I/O class, flakiness and
   blast radius rather than by unit/integration naming; a wave agent runs `fast`, the orchestrator
   runs `wave` at each wave boundary, and `full` runs at final integration and again independently
   at `impl-verify`. A depth is a whole-repository selection spanning every runtime the repository
   declares, so a Python-scoped card still runs the Node selection and the reverse — the split must
   not encode the known cross-language miss as policy. Membership is fail-closed: a test class not
   listed at a shallower depth **is** `full`.
8. **No gate point defaults shallower than `full` until a recall measurement passes.** Acceptance: a
   set of seeded defects is applied one at a time at a fixed revision; for each, the reddened set is
   captured under `full` and under the candidate depth; the depth is admitted at a gate point only
   where it caught every defect `full` caught. Cost measurement alone does not admit a depth.
9. **A flaky test moves to at least `wave` immediately.** Acceptance: flaky means the same test
   producing both outcomes on one unchanged tree inside one round. A test meeting it leaves the fast
   lane in the round that observed it, the round's report names it, and an entry recorded flaky may
   not carry a shallower depth. A flake observed during `impl-verify` is recorded as an `IV-nn` row
   naming the class — the independent verifier reports it and edits no fixture.
10. **Skills record and run a target repository's lane commands rather than imposing a taxonomy.**
    Acceptance: `impl-guide` discovers the target repository's `fast`/`wave`/`full` commands once at
    plan time and records them in the guide's existing execution-plan table; `start-impl` runs the
    recorded fast lane; a missing, unreadable or malformed declaration means that depth **is**
    `full`. The toolkit ships no per-repository tier taxonomy and no threshold of its own.
11. **Make the suite measurably faster by the three measured mechanical wins**, each independently
    verifiable:
    - resolve git for test runs to a non-shim binary — 36.0 ms → 13.8 ms per call, measured;
    - memoize `_markdown_link_destinations` (`tests/test_goal_loop_contract.py:300`), which parses
      byte-identical Markdown 3,815 times inside one test — one `@functools.lru_cache` line took
      that test from 167.4 s to 34.8 s, still green;
    - run the published Python gate concurrently — proven at 338.7 s against 599.2 s on a six-module
      sample, with all four coverage floors still measured.
12. **Profile the suite and keep the profile honest.** Acceptance: a depth budget or promotion
    decision is derived only from a profile taken with no other measurement process running, and the
    recorded profile carries its own wall clock beside the commit it was taken at. The profile that
    produced the numbers in this specification was contended — its 166.7 s worst test measures
    107.95 s standalone — so absolute seconds here are upper bounds and every figure must be
    re-derived on a quiet machine before it is written into a budget.

## Operator decisions of 2026-08-24

The operator was walked through the open items and answered. `P2` and `P4` move into `## Asked for`
as items 13 and 14; both open questions are answered below; `P1` and `P3` dissolved into tasks
before the walkthrough, on evidence recorded there.

| Item | Decision | What it means |
|---|---|---|
| `P2` — concurrency in the published gate block | **accepted** | The documented Python gate command runs one process per module concurrently, and the change lands in all four byte-identical copies (`CLAUDE.md`, `AGENTS.md`, `README.md`, `.github/workflows/tests.yml`). The implementing card must measure all four coverage floors under the concurrent runner before claiming the change; assumption `A-02` in the source report stays gated until it does. |
| `P4` — git process fan-out | **accepted**, with the magnitude corrected after the decision | Both sites are in scope: the per-path `git show` loop in `references/finding_guard.py` and the four-process commit validation in `tools/context_packet.py`. See the correction note below — the production per-run saving is far smaller than presented at decision time, and the operator may revise on the corrected figures. |
| Open question 1 — the compact-transport candidate | **fix the accounting first, then decide** | The double-counted verification arm is repaired so a valid paired reading exists; only then is the candidate enabled or deleted. It is the one item permitted to remain in the third state for one round, and that exception is recorded rather than silent. |
| Open question 2 — the Node half at `impl-verify` | **the verifier runs both suites** | Independent verification re-runs the Node block rather than trusting the integration run from another session, at a measured 194 s. Verifier independence outranks the saving. |

**Correction owed on `P4`.** At decision time this was presented as "about 145 s per gate run, and the
only speed fix that also helps CI". Measured afterwards, that is wrong in production: one
`references/finding_guard.py check` spawns 54 git processes against `HEAD`, 58 against `HEAD~5` and
71 against `HEAD~20`, so the per-run saving is roughly 1.5 s, not 145 s. The 145 s figure was
measured inside the test suite, where the same fan-out is exercised thousands of times — chiefly by
`tests/test_context_packet.py`. The saving is therefore real and does reach CI, because CI runs the
suite, but it is a test-speed win obtained by changing production code rather than a per-gate
production win. Part of it also evaporates with the wave-2 deletions, since the shadow tests that
hammered the same paths are being removed.

## Proposed (not asked for)

1. **P1 — Record the git resolution as a host fact in CLAUDE.md rather than manipulating `PATH`
   from the test bootstrap** · **accept / drop / defer** — Serves anyone who dislikes a test harness
   editing its own environment. The measured win is a developer-machine win only: CI runners have a
   real git, so this buys the pipeline nothing and shortens only the loop you personally sit
   through. Cost of accepting: the saving depends on each developer configuring their machine, and
   nothing enforces it. Cost of declining: the repository resolves `PATH` for test runs, which is a
   behaviour some reviewers will object to on principle.
2. **P2 — Pin the concurrency change into all four mirrored gate-block copies and CI** ·
   **accept / drop / defer** — The published block is mirrored byte-identically in `CLAUDE.md`,
   `AGENTS.md`, `README.md` and `.github/workflows/tests.yml`, and two contract tests enforce that.
   Sharding is the largest single wall-clock lever, but changing the published block touches CI,
   which has been red for weeks for reasons unrelated to this work. Cost of accepting: the change
   lands in a pipeline nobody can currently observe succeeding. Cost of declining: the win stays a
   local convenience and the documented gate keeps its 36-minute serial cost.
3. **P3 — Delete `tests/role_d2_integration.py` (562 lines) along with the shadow apparatus** ·
   **accept / drop / defer** — It is deliberately named off the discovery pattern and documents
   itself as outside the fast default. If the machinery it integrates is deleted it has no subject;
   if it is kept it becomes the only declared `heavy` target. Cost of accepting: one fewer
   integration proof. Cost of declining: a 562-line module testing deleted code.
4. **P4 — Fix the N+1 git plumbing inside `references/finding_guard.py` and `tools/context_packet.py`**
   · **accept / drop / defer** — Both read one fact per git process where one process returns
   several: `_validate_repository_and_commit` spawns four where one `git rev-parse` with three
   arguments suffices, and the staged-blob loop spawns one `git show` per path where one
   `git cat-file --batch` serves all. Measured at roughly 85 s and 60 s respectively, and unlike the
   other wins these touch production code on the mandatory gate path. Cost of accepting: production
   changes whose only justification is speed. Cost of declining: the waste stays in every gate run,
   including CI.

## Open questions

- Does the deletion in item 2 extend to `tools/context_packet.py`'s candidate half and
  `tools/lifecycle_gate_dispatch.py`'s, or only to the two tools with no default-route consumer at
  all? Both of those files **are** on default routes today, so deleting them wholesale is not
  available; only their candidate arms are in question, and the answer changes the line count by
  roughly 2,000.
- Should `full` at `impl-verify` remain the complete documented block including the Node half, given
  that the Node half is 194 s and the verifier already ran `full` at integration in a different
  session? Keeping it is the safer reading of independence; dropping it is the single largest
  remaining saving at that gate point.

## Out of scope

- Any implementation, commit, push, merge, tag, worktree creation, Goal activation, `/impl-guide` or
  `/start-impl` in this planning turn.
- Re-running or repairing the previous cycle's blocked verifications. Their inputs are immutable and
  the correct exit is a fresh attempt, not a retroactive repair.
- Affected-test selection driven by a dependency graph (the operator's T0). Most tests here depend on
  Markdown files rather than Python imports, so no import graph would find them; the derivation
  method is recorded so a later round need not re-derive it, and nothing is built now.
- A fifth reasoning tier, a second resolver, a lifecycle or routing state store, a flake-rate
  tracker, a quarantine directory, or a retry runner.
- Changing CI's red state, whose cause remains an unconfirmed Actions-billing hypothesis.
- Lowering any coverage floor. Three of the four currently pass with zero margin, which is a
  separate risk this cycle does not address.
