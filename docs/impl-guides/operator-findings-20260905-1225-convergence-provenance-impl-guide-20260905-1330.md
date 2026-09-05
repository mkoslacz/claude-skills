*plumbrule v12.0.1*

# Implementation guide — the consolidated flow repair: one round that lands every mechanism a real round needs, in the order no intermediate tree breaks

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`
**Generated:** 2026-09-05 13:30:00 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `112cf46`

## Why one guide and not four

Three rounds of this cycle each repaired one mechanism, and each round's verification was refused by
a mechanism the round had not repaired. The refusal was never a defect of the cards: round 1's tree,
round 2's tree and round 3's tree were all green, and the only ref that has left the open set in
this cycle left because the operator confirmed a decision row. The pattern is structural — protected
admission is one gate that consumes the output of five mechanisms at once, so repairing them one
round at a time is a repair that can never be admitted.

This guide lands all of them in one `/start-impl` attempt, wave by wave, in the order a
seven-reader deep-read and its critic derived so that **no intermediate tree reddens a reader**: code
with zero mandatory-path Markdown bytes first (waves 1–3), then every mandatory-path sentence
atomically with the reader constant that pins it (wave 4), then the two modules whose own readers
change last (wave 5), then the context-budget re-record as the round's final write. The operator's
`D-07` authorises this round's verification to be admitted on the operator's authority where the
**pre-repair** mechanism refuses it; its discharge condition is the round after this one running
with no override at all.

All four source findings clear the `medium` floor — two `critical`, two `high` — and all four become
cards. Five further open refs are cited as additional sources where a card's subject is a
still-open recurrence of theirs, per `CLAUDE.md`'s rule that a card names every open recurrence:
`…-1855.md#IV-03` (the writer `final_head` equality, measured 2026-09-04), `…-1901.md#IV-04` and
`…-1900.md#IV-09` (rounds that recorded no wave-gate status and no receipt), `…-0527.md#IV-01` (the
red content-contract module) and `…-0559.md#OP-03` (the context-budget cherry-pick collision).

## Subject recurrence (impl-guide Step 1.7) — counted under the definition this guide repairs

The gate as written counts non-attempts; the operator's definition, carded here as `IMPL-8`, counts
only attempts that did not land. Both counts are given so the reader can see why the current rule
fires and the repaired one would not.

| Subject | Prior cycles as the rule counts today | Of which attempted (a card written, executed, outcome recorded) | Verdict under the repaired rule |
|---|---|---|---|
| writer evidence / HEAD equality (`IMPL-1`) | 3 — rounds 1, 2, 3 of this cycle | **2** attempted (round 2 repaired the rule; round 3 built the generator), 1 emitted `IV-03` without a card | below both thresholds; carded |
| a commit contains what its gate passed (`IMPL-2`) | 0 | 0 | first naming |
| which executable a delegated launch runs (`IMPL-3`, `IMPL-4`) | 1 — round 3's `IMPL-2` pinned model and effort | 1 attempted, it closed its own findings' readings | converged cycle; carded for the remaining coordinate |
| hand-maintained context-budget figures (`IMPL-5`) | 2 — `…-0559#OP-03` and `F-07` | **0** attempted — both recorded the collision, neither built a writer | zero attempts; carded |
| the red content-contract readers (`IMPL-7`) | 5 — the `…-0527#IV-01` lineage | **0** attempted — every cycle wrote a decision or a superseding report | zero attempts; carded, **with no boundary moved** |
| the recurrence gate itself (`IMPL-8`) | 0 — four reports cite it, none touched its arithmetic | 0 | first naming |

Under the rule as it stands today, the red-module subject shows five prior cycles and would stop
this guide before `IMPL-7` is written. Under the rule the operator stated, it shows zero attempts.
That disagreement **is** `OP-01`, and this guide proceeds under `D-07` with both counts recorded.

## Test baseline

`Ran 2768 tests in 393.6s across 56 modules (2 failed)` from `python3 tools/concurrent_test_run.py`
with Node 22 on `PATH`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`, an ancestor of this
guide's base (`git merge-base --is-ancestor 5b4b2ab HEAD`, exit 0). The two red modules are
`tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`. **`IMPL-7` repairs
four over-matching readers inside the first and moves no rule boundary; every other card leaves both
modules exactly as red as they are.** No Definition of Done here depends on either being green.

## Two hazards every agent reads before touching anything

1. **Captured bytes exist in no object store.** `tools/round_evidence.py capture` hashes with
   `git hash-object --stdin` and never `-w`, so a capture records OIDs it never wrote. Round 3's two
   integrator-modified blobs (`8040727b…`, `0764a3e6…`) live only in the dirty worktree
   `/Users/botmateusz/workspaces/claude/claude-skills-codex-r3`; round 2's may be in the same state in
   `…-codex-r2`. **No card removes either worktree**, and `IMPL-1` makes `capture` write the objects
   it hashes so this can never recur.
2. **Every mandatory-path byte moves a recorded figure asserted as a byte-exact equality.** Waves
   1–3 touch no `*/SKILL.md` and no `references/*.md`, on purpose. Wave 4 and wave 5 move figures,
   and the re-record is the round's **last** write, run by the integrator, never by a card.

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| The two-commit round: a writer's bytes committed verbatim, then the integrator's amendments as a named second producer | IMPL-1, IMPL-6 | `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `start-impl/SKILL.md` | every later round |
| A verification whose every writer row is a projection of two files nobody typed | IMPL-1 | `tools/round_evidence.py admitted-state`, `tools/protected_runtime_record.py` | `impl-verify` |
| A gate that commits exactly its own subject | IMPL-2 | `tools/lifecycle_gate_dispatch.py --then-commit` | every lifecycle commit |
| A delegated launch that resolves its executable and can be hosted by the local daemon | IMPL-3, IMPL-4 | `tools/codex`, `tools/codex_thread.py` | every delegated round |
| A context-budget re-record derived live in under a second | IMPL-5 | `tools/context_budget_rerecord.py` | the integrator, every wave |
| A recurrence gate that counts attempts, and a paperwork gate with its own name | IMPL-8 | `impl-guide/SKILL.md`, `review-cycle/SKILL.md`, `references/continuous-mode.md` | every planning session |

---

### IMPL-1: Writer evidence a real round can produce, admitted through the two-commit shape

**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-03
**Source:** docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-03
**Source:** docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-04
**Source:** docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-09
**Severity/Priority:** critical
**Workstream:** A — provenance and admission, code only
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`

#### Context

`tools/round_evidence.py:254` — `if changed == entries:` — is the whole anti-laundering property of
the pipeline: a writer row may name only the one commit whose entire change from the base is exactly
the writer's captured bytes. Nothing downstream compares blobs: `validate_writer_provenance`
(`tools/worker_terminal_record.py:551`) compares path sets per writer and reads `produced[path]`
from `tree(final_head)`, not from the capture, so if that equality were loosened a writer row could
silently carry an integrator's bytes and every later check would pass. **The equality must not
change.** What must change is the round's shape and the six things around the equality that refuse
the shape a real round has.

Round 3, measured: 14 of the writer's 16 captured blobs are byte-identical in the delivery commit
and 2 are not — the two files the integrator repaired after the whole-tree run demanded it. `collect`
exited 1 with `writer '01a070b8-…' has no commit matching its captured output`. Every round in this
cycle had an integrator repair. And the same equality had already been measured structurally
impossible on 2026-09-04 by `…-1855.md#IV-03`, never carded.

The design that keeps the guarantee, proved end to end in the deep-read against a synthetic
two-commit repository and adversarially re-checked: **the orchestrator commits the writer's captured
bytes exactly and alone as commit `W`, then commits its own repairs and the round's documents as a
second commit `I` attributed to an integration writer whose capture is taken with
`--expected-base W`.** The writer's capture resolves to `W` by the unchanged equality; the
integration capture resolves to `I`; the union covers the admitted tree. Laundering still refuses
(a writer capture rewritten to the integrator's blobs has no matching commit), omitting the
integration capture still refuses (`admitted tree changed paths differ from terminal writer union`),
and two plan agents claiming one path still refuse.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('tools/round_evidence.py').read_text();print({'resolve_requires_exact_equality':'if changed == entries:' in t,'mentions_an_integrator_or_repair_writer':bool(re.search(r'integrator|repair',t,re.I)),'control_the_resolver_exists':'def resolve_produced_commit' in t})"` — run from the repository root. Exact over source text; negative control: `control_the_resolver_exists` must be `True`.

Value at emission: `{'resolve_requires_exact_equality': True, 'mentions_an_integrator_or_repair_writer': False, 'control_the_resolver_exists': True}`

For the additional sources: `…-1855.md#IV-03`'s reading is `git rev-list --count 8a6782acc3fe075d3b73fe8cd4287a73746973cb..HEAD` then `python3 tools/protected_runtime_record.py --validate <the exact JSON quoted in that report>`, value at emission `13` and `BLOCKED: writer final HEAD differs from expected/admitted HEAD`; `…-1900.md#IV-09`'s reading counts `blocked_field: 1, receipt_objects: 1` in `…-impl-report-20260904-1835.md`, an immutable artifact whose count cannot move — that ref closes by this card making the *next* report carry receipts, which its verification measures; `…-1901.md#IV-04`: `source carries no expected-effect row`.

#### What to do

The change set is one row per change; the resolver's equality at `tools/round_evidence.py:254` is
**not** in it and stays byte-for-byte.

1. **`tools/worker_terminal_record.py` `normalize_ownership` / `_overlaps` (376-391).** An ownership
   overlap is a defect *unless* the path is claimed by exactly two workers of which exactly one
   carries `role: "integration"` in its manifest entry. An integrator amending a writer's file is a
   recorded amendment; any other overlap is still ambiguous attribution and still refuses with the
   existing message. The pre-launch agent-vs-agent overlap in `tools/launch_preconditions.py:264-271`
   is a different rule with a different message and does not change.
2. **`tools/round_evidence.py` `generate_round` (320).** The manifest entry for an agent-less
   integration capture carries `"role": "integration"`, derived structurally from
   `snapshot.get("agent") is None`, so the marker step 1 reads is never a string a caller types.
3. **`tools/round_evidence.py` `capture` (162-221).** Three changes. (a) Write the objects it hashes:
   `git hash-object -w --stdin`, so a captured OID always exists in the object store and the hazard
   above cannot recur. (b) Record its own code-owned write instant as `captured_at` (RFC 3339, taken
   the way `declare` takes its instant at 154-158) — this is the `joined_at` admission consumes.
   (c) Record the workspace's closeout decision at capture time (`retained-clean` / `dirty` plus the
   `git worktree list --porcelain` reading) instead of re-running `status` on a path that may be
   gone: today a removed worktree passes vacuously because `workspace.exists()` is `False`, so the
   check proves nothing exactly when it looks satisfied. An integration capture (`--integration-owner`)
   must accept `--runtime`/`--record` and derive `owner` and `terminal_state` from the adapter as the
   worker path does, instead of hard-coding `"complete"` at 180; keep the clean-tree requirement.
4. **`tools/round_evidence.py` `git()` (48-56).** A `merge-base --is-ancestor` refusal names both
   commits; today it prints `Git merge-base refused: ` with an empty tail, measured.
5. **`tools/round_evidence.py` `collect` (338-342).** Emit additionally `"writers"` — the exact
   `admitted_state["writers"]` projection (`owner`, `final_head`, `workspace_closeout`, `joined_at`,
   `terminal_receipt`) — and add a subcommand `admitted-state --root <TR> --collected <json>
   --runtime <verifier runtime> --native <verifier record> --execution-owner <id> --verdict-owner
   <id> --output <state.json>` that derives `admission_started_at`, `no_history_run_id` and
   `verifier_resolved_*` from the verifier's own record through the existing adapters and every
   writer row from the collection. That deletes the single largest hand-typed surface a verifier has
   today (the whole `--state` JSON) without adding a state store: it is a projection of two files
   that already exist.
6. **`tools/protected_runtime_record.py` `produce_record` (1182-1302).** `--writer-native` becomes
   repeatable with a parallel repeatable `--writer-runtime`; the per-file writer rows are unioned
   through the existing `_merge_writers` (868-875) with a duplicate-owner refusal, so a Codex worker
   and a Claude-side integration writer can each be read by its own adapter. A writer row whose
   `admitted_state` entry carries a code-owned `terminal_receipt` **and** a `captured_at`-derived
   `joined_at` is admitted without a native record — the orchestrator is not a launched runtime and
   by construction has no launch receipt; every other owner still must appear in a native record.
   At `:326`, where a row **without** a `terminal_receipt` requires `final_head == expected_base`,
   admit `git merge-base --is-ancestor final_head expected_base` as the second legal shape, as
   `…-1855.md#IV-03` proposed and measured true on its own data (13 commits of ancestry).

Follow the pattern in: the fail-closed refusal style already in `tools/worker_terminal_record.py`,
and the adapter boundary `ADAPTERS` in `tools/protected_runtime_record.py`.

#### Scope
- Files: `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tools/protected_runtime_record.py`, `tests/test_round_evidence.py`, `tests/test_worker_terminal_record.py`, `tests/test_protected_runtime_record.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test builds a repository with a base, a writer worktree that changes two files, a capture, a verbatim commit `W`, then an integrator commit `I` that amends one writer-owned path and adds one document path, and an integration capture with `--expected-base W`; `collect` succeeds, the writer's `final_head` is `W`, the integrator's is `I`, and `validate_writer_provenance(…, admitted_head=I)` passes. **On the pre-change code the same input raises `ownership overlap`.**
- [ ] Three adversarial tests on the same fixture: the integration capture omitted raises `admitted tree changed paths differ from terminal writer union`; a writer capture rewritten to the integrator's blobs raises `has no commit matching its captured output`; two plan agents claiming one path still raise `ownership overlap`.
- [ ] `tools/round_evidence.py:254` reads `if changed == entries:` byte-for-byte after the change, asserted by a test that greps the source
- [ ] A test asserts every OID a capture records resolves with `git cat-file -t` in the repository it was captured from
- [ ] `produce_record` admits two writer native records of different runtimes, refuses a duplicate owner across them, admits an integration row on a code-owned `terminal_receipt` plus `captured_at`, and refuses the same row without them; and admits a receipt-less row whose `final_head` is an ancestor of `expected_base` while refusing one that is not
- [ ] `admitted-state` produces a `--state` file that `produce_record` accepts with no hand-edited field, driven over the fixture above
- [ ] The card's own reading returns `mentions_an_integrator_or_repair_writer: True` with the other two values unchanged
- [ ] `python3 -m unittest tests.test_round_evidence tests.test_worker_terminal_record tests.test_protected_runtime_record tests.test_launch_preconditions` exits 0
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` exit 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A writer whose capture is byte-identical to a commit that is **not** on the admitted line (the orchestrator committed in the writer's linked checkout, then cherry-picked) still resolves — the existing candidate-prepend at 241-246 stays, and `_ancestor(base, admitted)` rather than `_ancestor(head, admitted)` keeps that legal.
- Two writers in one wave each get their own verbatim commit and their own capture; the integrator's commit may amend either's paths and the union still accounts for every delivered path.
- A writer that changed nothing is a `no-op` receipt, never an omitted one, and never a writer the integrator "absorbs".
- An integration capture with a dirty tree still refuses: the orchestrator's amendment is a committed action or it is nothing.
- The relaxed overlap must not admit a path claimed by an integrator and **two** agents; the predicate is exactly-two-owners-one-of-them-integration.

#### Test scenarios
- **Unit:** the two-commit fixture is admitted end to end and refused end to end on the pre-change code, as the first DoD bullet states.
- **Unit:** the three adversarial cases refuse with the three named messages.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-6

---

### IMPL-2: A gate commits exactly its own subject and nothing else

**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-02
**Severity/Priority:** high
**Workstream:** A — provenance and admission, code only
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_lifecycle_gate_dispatch.py`, `tests/test_finding_guard.py`
**Test baseline:** `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`

#### Context

`references/finding_guard.py:2913-2914` already refuses foreign staged work — `foreign staged work is
outside the requested plan` — so the gate was never the gap. The gap is the window between the gate
and the commit: an operator runs the gate, does one more thing, commits. That window is how
`…-2115#OP-04`'s two defects were frozen into an immutable report (a settings revert sat staged) and
it is the exact shape of round 3's `5b4b2ab`, one commit carrying a writer's output and two integrator
repairs. A separate pre-commit reader re-opens the same window. The dispatcher already holds the plan
(`tools/lifecycle_gate_dispatch.py:842`, `849`), `.claude/settings.json` already grants it, and gate
execution is bounded to once per artifact — so the commit belongs on the dispatcher.

#### Reading at guide time

`python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_text();v=pathlib.Path('impl-verify/SKILL.md').read_text();l=pathlib.Path('references/review-lifecycle.md').read_text();print({'files_saying_stage_by_exact_path':sum(1 for t in (s,v,l) if re.search(r'[Ss]tage (this|the) report by exact path',t)),'files_forbidding_a_commit_while_foreign_work_is_staged':sum(1 for t in (s,v,l) if re.search(r'commit[^.]{0,90}(foreign|another artifact|unrelated)[^.]{0,40}stag',t,re.I)),'control_all_three_files_were_read':min(len(s),len(v),len(l))>1000})"` — run from the repository root. proxy: the second alternation stands for the ordering rule being stated at all; negative control: `files_saying_stage_by_exact_path` must be non-zero.

Value at emission: `{'files_saying_stage_by_exact_path': 2, 'files_forbidding_a_commit_while_foreign_work_is_staged': 0, 'control_all_three_files_were_read': True}`

This card delivers the **mechanism**; the three sentences that move this reading are `IMPL-6`'s, so
the reading is expected unchanged at the end of this card and moved at the end of wave 4.

#### What to do

1. **`references/finding_guard.py` `StagedPathEvidence` (314-320).** Add a trailing `blob: str = ""`,
   populated from the `_object` already unpacked at 2951 (`mode, _object, stage = index_entry`),
   empty on the `D` branch at 2938-2949. All four construction sites are positional with five
   arguments, so the defaulted field breaks none; `_plan_json` (`tools/lifecycle_gate_dispatch.py:781-800`)
   emits it, and the plan JSON becomes self-verifying evidence an auditor can diff against
   `git diff-tree`.
2. **`tools/lifecycle_gate_dispatch.py` `main()` (802-861).** Add `--then-commit` and
   `--message-file`. After `results = dispatch_plan(root, plan)` and after the observer block: refuse
   unless `--path` was given; refuse unless `results` is non-empty, `len(results) == len(plan.gates)`
   and the last exit is 0; re-derive `after = derive_staged_gate_plan(root, args.paths)` and refuse
   unless `after.executable` and `(disposition, gates, [(path, blob)…])` are equal to the plan's —
   naming the delta; then commit through the guard's hardened runner,
   `_GUARD_MODULE._git(root, "commit", "-F", <message file>)`, index-only, no pathspec, no `-a`, no
   `-m`, no `--amend`, no `--no-verify`, no push, no tag; print the SHA and return its status.
3. Three constraints the implementation must not violate: the commit is not a gate and never enters
   `GATE_COMMANDS`, `executed_gate_transcript` or `_argv_sha256`; `--then-commit` is
   orchestrator-only and its `help=` says so, because a delegated runtime's `git add` exits 128 by
   construction; the dispatcher still never reads Markdown — it passes a file path to `-F`.

#### Scope
- Files: `references/finding_guard.py`, `tools/lifecycle_gate_dispatch.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_finding_guard.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A test stages one artifact, runs the dispatcher with `--execute --then-commit --message-file`, and asserts a commit exists whose tree change is exactly that artifact; a second test stages a foreign path after the gate and before the commit and asserts the commit is refused with a message naming the path; a third re-stages the gated path with different bytes and asserts refusal on the blob
- [ ] `_plan_json` carries `blob` and `tests/test_lifecycle_gate_dispatch.py:947`'s existing assertions still pass
- [ ] A test asserts `--then-commit` never appears in the gate transcript and that `GATE_COMMANDS` is unchanged
- [ ] `python3 -m unittest tests.test_lifecycle_gate_dispatch tests.test_finding_guard` exits 0
- [ ] `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` and `--include='tools/*' --fail-under=83` still pass on the combined whole-tree dataset
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A dispatcher run without `--execute` never commits, whatever other flags are present.
- A red gate never commits: the fail-stop prefix is shorter than `plan.gates`, and that alone refuses.
- `git commit` exiting non-zero (a hook, a lock) is returned as the dispatcher's own status, never swallowed.
- A `D`-status path has no blob and compares as the empty string on both sides.

#### Test scenarios
- **Unit:** the three staged-window cases above — clean, foreign path, re-staged blob.
- **Unit:** `--then-commit` without `--path` refuses before deriving anything.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-6

---

### IMPL-3: The delegated launch resolves the executable it runs, and the preflight measures that same executable

**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04
**Severity/Priority:** high
**Workstream:** B — the delegated launch
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`

#### Context

This host carries two installs: `/usr/local/bin/codex` at `codex-cli 0.153.3` (npm) and
`~/.local/bin/codex → ~/.codex/packages/standalone/current/bin/codex` at `0.153.4`, installed on
2026-09-05 so that `codex remote-control` could run. The installer prepended `~/.local/bin` in
`.zprofile`, so a fresh terminal resolves one and a shell inheriting the older environment resolves
the other. The launch says `codex exec` and lets `PATH` decide; `installed_codex_version()`
(`tools/launch_preconditions.py:75-84`) runs a bare `codex --version`, so **the preflight and the
launch can measure different binaries by construction** — invisible today only because both pass the
`(0, 153, 3)` floor.

**A correction the source finding needs and this card carries:** `OP-04`'s causal sentence says the
daemon manages the standalone so a run through the other binary is invisible to it. Measured against
the running daemon, that inference does not hold — this cycle's exec threads from rounds 1–3 were all
produced by the npm binary and all sit in the daemon's own thread store, retrievable with
`thread/list {"sourceKinds":["exec"]}`; invisibility is `source == "exec"` plus `status ==
"notLoaded"`, a property of how `codex exec` runs, not of which file ran it. Pinning the binary
therefore changes the version floor and reproducibility — this card — and changes nothing about
what the operator can watch, which is `IMPL-4`. `outcome-review` must read `OP-04` with that
correction, or it will measure the binary pin and report zero effect on visibility.

#### Reading at guide time

`python3 -c "import json,os,pathlib,re;allow=[a for a in json.loads(pathlib.Path('.claude/settings.json').read_text())['permissions']['allow'] if 'codex exec' in a];r=pathlib.Path('references/runtime-execution.md').read_text();sec=r.split('## Delegated execution')[1].split(chr(10)+'## ')[0];installs=[p for p in ('/usr/local/bin/codex',os.path.expanduser('~/.local/bin/codex')) if os.path.exists(p)];print({'codex_installs_on_this_host':len(installs),'grants_pinning_an_absolute_binary':sum(1 for a in allow if '/codex' in a),'section_names_which_binary_to_launch':bool(re.search(r'which (codex )?binary|absolute path to the (codex )?executable|resolved codex path',sec,re.I)),'control_the_section_pins_a_sandbox':'--sandbox' in sec})"` — run from the repository root. This reading crosses the repository boundary on purpose; proxy: the third alternation stands for the section naming the executable it launches; negative control: `control_the_section_pins_a_sandbox` must be `True`.

Value at emission: `{'codex_installs_on_this_host': 2, 'grants_pinning_an_absolute_binary': 0, 'section_names_which_binary_to_launch': False, 'control_the_section_pins_a_sandbox': True}`

The reading's `grants_pinning_an_absolute_binary` counts `/codex` inside a grant, so a
repository-relative `tools/codex` launcher moves it to 2 while keeping the grant host-neutral; the
prose half of the reading is `IMPL-6`'s and moves at the end of wave 4.

#### What to do

1. **Ship `tools/codex`, a repository-relative launcher**, that resolves
   `${CODEX_HOME:-$HOME/.codex}/packages/standalone/current/bin/codex` and `exec`s it, refusing by
   name when the standalone is absent (the exact message the installer prints today). Choose its
   language on evidence: an extensionless shell file is swept by no gate here (`shellcheck` matches
   `*.sh` only), and an extensionless Python file needs its own name in the mypy/ruff configuration
   or it is unchecked — state which you chose and add the coverage.
2. **`.claude/settings.json` lines 74-75.** Replace — never append beside — the two `codex exec`
   grants with `Bash(tools/codex exec --cd . --model gpt-6-astra --sandbox read-only*)` and the
   `workspace-write` twin. `CLAUDE.md`'s prune rule is why replacement is mandatory: an entry left
   behind keeps granting the unpinned `PATH`-resolved launch. Keep the sandbox value as the last token
   before the trailing `*` — the earlier source's `OP-01` reading matches `--sandbox (\S+?)\*?\)`.
   Verify by hand against every reader in `tests/test_lightweight_contract.py`: `Path(tokens[0]).name
   == "codex"`, `tokens[1:2] == ["exec"]`, a working-directory flag present, more than three tokens,
   no `/Users/`.
3. **`tools/launch_preconditions.py::installed_codex_version`.** Measure the executable the launch
   runs — the launcher's resolution, or an explicit argument — never a bare `codex`; the round record
   states the resolved absolute path and its `--version`.
4. **`tools/round_evidence.py declare`.** The `--calls` artifact is the **executed** argv captured by
   the launcher, never a hand-written copy; round 3 declared a pin and launched without one.
5. **`tools/tier_honouring.py:24-26`.** Correct the module's own claim: the comparison detects a
   *changed* pair against the declaration, not an *unpinned* one — round 3 exited 0 on a pair that
   came from `~/.codex/config.toml`.

#### Scope
- Files: `tools/codex`, `tools/launch_preconditions.py`, `tools/round_evidence.py`, `tools/tier_honouring.py`, `.claude/settings.json`, `pyproject.toml`, `tests/test_lightweight_contract.py`, `tests/test_launch_preconditions.py`, `tests/test_tier_honouring.py`
- New files: `tools/codex`
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `grants_pinning_an_absolute_binary: 2` with `codex_installs_on_this_host` unchanged and the control still `True`
- [ ] The three delegated-grant tests in `tests/test_lightweight_contract.py` pass unchanged against the new grants, and a new test asserts no bare `codex exec` grant remains
- [ ] A test asserts `installed_codex_version()` and the launcher resolve the same absolute path
- [ ] A test asserts `declare` refuses a `--calls` artifact that is not the executed argv (shape: it carries the launcher's own recorded `argv`, or it is refused)
- [ ] `python3 -m unittest tests.test_lightweight_contract tests.test_launch_preconditions tests.test_tier_honouring` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- No `/Users/` in any grant, before or after — the launcher is what keeps the grant host-neutral.
- A host with **no** standalone install gets a named refusal from the launcher, never a silent fall-through to `PATH`.
- `CODEX_HOME` set overrides `$HOME/.codex`.
- The launcher is itself under a quality gate, whichever language it is written in.

#### Test scenarios
- **Unit:** with `CODEX_HOME` pointed at a fixture holding a fake standalone, the launcher execs it and the preflight reports that fixture's version string.
- **Unit:** with the fixture's standalone absent, the launcher exits non-zero with the installer's exact message.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-4, IMPL-6

---

### IMPL-4: A delegated round the operator can watch — the daemon hosts the thread

**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04
**Severity/Priority:** high
**Workstream:** B — the delegated launch
**Wave:** 2
**Reasoning tier:** high
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`

#### Context

The operator's stated requirement is to see a delegated run from a phone. The daemon is running,
pairing is complete — `remoteControl/client/list` returns a Mac and an iPhone — and the missing half
is exactly one thing: a `codex exec` run never becomes a thread the daemon hosts. `codex exec` exposes
no `--remote`, `--listen` or `--sock`; `thread/loaded/list` returns `[]`; `thread/list` excludes
`source: "exec"` by default. There is no headless CLI shape that registers.

The only non-interactive route is to be an app-server client: connect to
`${CODEX_HOME:-$HOME/.codex}/app-server-control/app-server-control.sock`, upgrade to a WebSocket on
path `/`, then `initialize` → `initialized` → `thread/start {cwd, model, sandbox, approvalPolicy}` →
`turn/start {threadId, input, effort, model}` and consume notifications until `turn/completed`. A
daemon-hosted thread writes the **same rollout JSONL** with the same `session_meta` and terminal
`task_complete` the writer adapter already reads, and `thread/list` returns that rollout's `path`,
so the record is located rather than searched for. The control socket is uid-gated and carries no
token: any process as the operator can spend the account, so the client is granted argv-shaped, one
grant per admitted sandbox value, exactly like the launch it complements.

#### Reading at guide time

The source's reading is `IMPL-3`'s. This card's own observable is host state, not repository text,
and is stated as a manual observation for the verifier: **who reads which observable** — the
verifier connects to the control socket, sends `initialize`, `initialized` and
`thread/list {"sourceKinds":["exec","appServer"],"limit":50}`, and reads whether the round's thread
id appears with `status` other than `notLoaded`. Value at emission: the three delegated rounds of
this cycle appear only under `sourceKinds: ["exec"]`, every one `status: notLoaded`.

#### What to do

1. **Ship `tools/codex_thread.py`**, a client that performs the sequence above over the Unix socket,
   pins `model` and `sandbox` on `thread/start` and `effort` on `turn/start` from the resolved
   coordinates (never from config), streams notifications to a log, exits with `turn/completed`'s
   status, and prints the thread id and the rollout `path` `thread/list` reports. It resolves the
   socket under `CODEX_HOME` the way `IMPL-3`'s launcher resolves the binary.
2. **Grants.** `Bash(python3 tools/codex_thread.py --cd . --model gpt-6-astra --sandbox read-only*)`
   and its `workspace-write` twin — same shape rules as `IMPL-3`, sandbox value last before `*`.
3. **`start-impl`'s launch resolution** chooses between `tools/codex exec` and `tools/codex_thread.py`
   by whether the daemon socket exists and answers `initialize`; both produce a rollout the writer
   adapter reads, so nothing about the evidence contract differs between them. The prose for that
   choice is `IMPL-6`'s; the resolution logic itself lives here.

#### Scope
- Files: `tools/codex_thread.py`, `tests/test_codex_thread.py`, `.claude/settings.json`, `tests/test_lightweight_contract.py`
- New files: `tools/codex_thread.py`, `tests/test_codex_thread.py`
- Dependencies: none

#### Definition of Done
- [ ] A test drives the client against a fake app-server over a temporary Unix socket that speaks the same JSON-RPC over WebSocket, and asserts the exact ordered method sequence, the pinned `model`/`sandbox`/`effort` fields, and that the client exits non-zero when `turn/completed` never arrives within its bound
- [ ] A test asserts the client refuses to start when the socket is absent, by name
- [ ] The grants pass every delegated-grant reader and a test asserts the client's grant pins a sandbox the same way the launch's does
- [ ] One real read-only check against the live daemon, recorded in the implementation report: `initialize` → `initialized` → `thread/list {"sourceKinds":["exec"]}` returns this cycle's three exec threads with `status: notLoaded` — the value at emission reproduced, with no turn started
- [ ] `python3 -m unittest tests.test_codex_thread tests.test_lightweight_contract` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A bare JSON line written to the socket is disconnected by the daemon; the client must perform the WebSocket upgrade itself.
- `codex app-server proxy --sock …` is a raw byte relay and performs no upgrade; the client treats it as transport only.
- The client never reads `~/.codex/config.toml`; every coordinate arrives on its argv.
- A daemon that is not running is a named refusal, and the round falls back to `tools/codex exec` with that fact recorded — never silently.

#### Test scenarios
- **Unit:** the fake-server sequence test above, including a server that drops after `thread/start`.
- **Unit:** absent socket → named refusal; present socket, `initialize` error → named refusal.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: IMPL-3
- Blocks: IMPL-6

---

### IMPL-5: The context budget re-records itself from a live derivation

**Source:** docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-03
**Severity/Priority:** high
**Workstream:** C — bookkeeping that every prose edit trips
**Wave:** 3
**Reasoning tier:** high
**Test baseline:** `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`

#### Context

Twelve derivable figures across three files are hand-maintained on every mandatory-path prose edit,
and the only detector is a 400–570 s whole-tree run: `families.{f}.measured_max_bytes` and
`measured_max_skill`, `flow_speed_remeasurement.{current_measured_max_bytes, delta_bytes,
component_deltas}`, the generated `flow_speed_remeasurement_rationale`, the module mirror
`FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY` in `tests/test_skill_behaviour.py:888-949`,
`mandated_delivery_round.{mandatory_path_bytes, distinct_bytes}`, and the two figures in
`CLAUDE.md`'s `## Current state` ledger sentence. **No writer of any of them exists anywhere in the
repository** (`grep -rln "context-budget" tools/ references/` → one file, which reads a different
quantity). `…-0559#OP-03` measured the collision this produces — two cards recording the same
measurement, colliding on cherry-pick — and `F-07` measured its cheapest instance: a 19-byte
integrator repair that only the **second** whole-tree run found. The full derivation costs 0.80 s.

#### Reading at guide time

`python3 -c "import re,pathlib;t=pathlib.Path('impl-guide/SKILL.md').read_text();s=t.split('### Step 4:')[1].split('### Step 5:')[0];f=lambda p:len(re.findall(p,s,re.I));print({'declares_files_line':f(r'- Files:')+f(r'declared file'),'tests_actually_touch':f(r'test[^.]{0,60}actually touch')+f(r'beyond its declared')})"` — run from the repository root.

Value at emission: `{'declares_files_line': 2, 'tests_actually_touch': 0}` — the source's own reading, which the fourth wave relation has since moved; this card's effect on the source is stated in its DoD as the collision class it removes, not as this reading.

#### What to do

1. **Ship `tools/context_budget_rerecord.py`** with `check` (exit 0/1, writes nothing) and `apply
   --since <sha>` (rewrites, then self-checks; `--since` defaults to the fixture's last commit),
   plus `--allow-handover`, `--round-label`, `--guide`, `--json`. It derives everything live from
   `tests/test_skill_behaviour.py`'s own functions — `invocation_files`, `invocation_bytes`,
   `load_fixture`, `mandated_delivery_round`, `canonical_flow_speed_context_rationale` — and never
   types a number.
2. **It writes exactly three files and only the CURRENT fields**: the fixture (parse with `json.load`,
   mutate in place, serialise `indent=2, ensure_ascii=True` — the round-trip is byte-identical on the
   live file and `ensure_ascii=False` is a 70-line diff); the `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY`
   literal, located by its unique anchor and brace-matched, **never** by a family-name regex
   (`CLAUDE.md`'s own gotcha: `"review": {` appears in several dicts), emitted without trailing commas
   so `ruff format` is idempotent; and `CLAUDE.md`'s two ledger figures through the reader's own
   `CONTEXT_LEDGER_CLAIM` pattern, group 2 only, inside `## Current state` only.
3. **Component deltas accumulate incrementally from `--since`**, never re-derived from the base
   commit — a re-derivation would rewrite ten rounds of recorded attribution by 164–3,223 B per entry
   to make the arithmetic prettier.
4. **It refuses before writing anything, exit 2, naming the family and both figures**, on: a
   `--since` whose re-derived maxima do not equal the fixture's recorded ones; a ceiling breach; a
   `headroom_rule` floor violation; a `headroom_acknowledgement` that would be newly owed; a maximum
   changing hands without `--allow-handover`; a component file no longer on the maximum skill's path.
   **It never writes a ceiling, a `previous_*` field, any retained receipt or rationale, `version`,
   `unit`, `measured_at_commit`, `families.json`, or the gotcha bullet at `CLAUDE.md`'s
   `## Gotchas`.**
5. **Mypy boundary.** `[tool.mypy]` in `pyproject.toml` covers `tools` and `references` under
   `strict`; a tool importing `tests.test_skill_behaviour` resolves those names to `Any`. Either
   annotate the boundary explicitly or add `tests` to the file set — state which, and keep `mypy`
   green.

Follow the pattern in: `tools/skill_payload_budget.py`'s fail-closed refusal on a stale exemption.

#### Scope
- Files: `tools/context_budget_rerecord.py`, `tests/test_context_budget_rerecord.py`, `pyproject.toml`
- New files: `tools/context_budget_rerecord.py`, `tests/test_context_budget_rerecord.py`
- Dependencies: none

#### Definition of Done
- [ ] `apply` on the unchanged tree leaves all three files byte-identical — asserted by a test that runs it and diffs
- [ ] A test hands a synthetic budget whose live maximum exceeds its ceiling and asserts exit 2, the ceiling untouched, the family named
- [ ] `check` reddens on a `measured_max_bytes` moved by 1, on `mandatory_path_bytes` moved by 1, and when `CLAUDE.md` lags the fixture — each defect naming its field
- [ ] A test grows a mandatory-path file in a temporary checkout, runs `apply`, and asserts `green_control_context_remeasurement_defects`, `mandated_delivery_round_defects`, `headroom_acknowledgement_defects`, `headroom_rule_defects`, `recorded_ceiling_defects` and `context_ledger_defects` are all empty
- [ ] A test asserts the nine retained history constants in `tests/test_skill_behaviour.py` are byte-identical after `apply`
- [ ] The fixture's `ceiling_bytes` values are byte-identical before and after every test
- [ ] `python3 -m unittest tests.test_context_budget_rerecord tests.test_skill_behaviour tests.test_version_consistency` exits 0 and `python3 -m mypy` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A `--since` older than the fixture's last re-record makes incremental accumulation misattribute; the tool refuses on the mismatch rather than writing.
- A handover (a different skill becomes the maximum) is an operator-visible event and refuses without `--allow-handover`.
- The `design` family sits 402 B from its floor today; a growth there is a refusal, never a ceiling move.
- The module-constant edit must not touch `B0_CONTEXT_REMEASUREMENT_HISTORY` or its eight siblings — the recorded hazard, asserted.

#### Test scenarios
- **Unit:** the seven tests named in the DoD, each on a fixture or a temporary checkout.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-6

---

### IMPL-6: Every mandatory-path sentence the repair needs, landed atomically with the reader that pins it

**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-02
**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-03
**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04
**Severity/Priority:** critical
**Workstream:** D — the contract
**Wave:** 4
**Reasoning tier:** high
**Gate reader:** `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`

#### Context

Waves 1–3 land mechanisms and no mandatory-path Markdown. This card lands every sentence that
documents them, in one commit, each with the reader constant that makes its deletion redden — because
a literal added without its reader, or a reader without its literal, is red in either direction. It
also resolves the contradictions the deep-read enumerated between shipped rules: a delegated worker
told both to commit (`references/runtime-execution.md:730`, `references/worker-execution-protocol.md:334`)
and never to commit (`:394`); "measure and commit" (`start-impl/SKILL.md:296-299`) against "the commit
must equal the capture"; and the wave-gate field whose subject the round-2 collision left undefined.

#### Reading at guide time

The three source readings are `IMPL-1`'s, `IMPL-2`'s and `IMPL-3`'s, copied there verbatim with
their values at emission. This card is the one that moves their prose halves:
`files_forbidding_a_commit_while_foreign_work_is_staged` 0 → 3, `mentions_an_integrator_or_repair_writer`
already moved by `IMPL-1`, and `section_names_which_binary_to_launch` False → True.

#### What to do

Every sentence below is added, never substituted for an existing reader literal;
`delegated_execution_defects` and `gate_repetition_defects` read their constants as whitespace-normalised
substrings and redden by name on any removal.

1. **`references/runtime-execution.md`.** In `### Generated round inputs` (161-180): the two-commit
   rule — a delegated writer's bytes are committed verbatim first as their own commit, the
   orchestrator's re-measurement repairs and the round's reports go in a second commit as the
   integration writer's own output, and the workspace is closed with `git worktree remove` **after**
   the verbatim commit exists, never before, because a capture stores OIDs and the objects must
   exist. In the direct-admission section (229-244): the integration row is admitted on its
   code-owned capture, writer native records are enumerated one per writer. In `## Delegated
   execution`: the two paste-ready paragraphs the deep-read supplied — the launch resolves the
   executable it runs and never lets `PATH` choose, with the `CODEX_HOME` path and the rule that the
   preflight measures that same executable; and the daemon paragraph stating that `codex exec` is
   invisible to the daemon **and the binary is not the reason**, what does register, and that the
   control socket is uid-gated so the client is granted argv-shaped. In `## Isolated workspace`
   (around 714-736): the commit block is marked **not carried for a delegated execution runtime**,
   and the delegated closeout step is stated.
2. **`start-impl/SKILL.md`.** Step 6 (265-302): the two-commit rule in the integration paragraph, the
   re-measurement rule (a defect found in delegated output is repaired in the integration writer's
   commit, never folded into the writer's), the closeout step, and the launch resolution between
   `tools/codex exec` and `tools/codex_thread.py`. After 288: the subject of wave *N*'s
   `Wave gate exit status` entry is the gate over wave *N*'s own writer set at `<wave base>..<wave
   integration commit>`, taken before any report, worker-report, stage-table, `CLAUDE.md` or version
   commit; the post-report collection is a different subject and is never recorded there. At 448:
   `Worker terminal receipts` narrows to card-carrying workers, and a new field
   `- **Integration writer:** {the exact capture command and the base it will be taken from | not
   applicable}` follows it. Step 7: the two `context_budget_rerecord.py` invocations — `apply` before
   the whole-tree run with its three paths declared in the integration writer's owned set, and
   `check` immediately before committing. After 583: the 322-byte gated-commit sentence, verbatim:
   `Commit exactly what this gate passed and nothing else: never commit while foreign or unrelated
   work is staged, and re-derive the plan immediately before committing, because a path added,
   removed or re-staged since the gate — an integrator repair to a writer's file included — is its
   own staged gate and its own commit.`
3. **`impl-verify/SKILL.md`.** The admission paragraph (50-58) names the exact bundle the verifier is
   handed and the single `admitted-state` command that turns it into `--state`; a new
   `- **Round evidence collection:**` field in `## Verification moment` records the `collect`
   command, its exit status and the admitted HEAD; the same 322-byte sentence after 584.
4. **`references/review-lifecycle.md` `### Staged role gate`.** The same 322-byte sentence.
5. **`references/worker-execution-protocol.md:333-347`.** The isolated-workspace commit obligation is
   scoped to a harness worker and explicitly not to a delegated runtime.
6. **`impl-guide/SKILL.md` `### Step 4`, the fourth relation.** One sentence: the context-budget
   re-record is the integration writer's step, so two cards that both grow a mandatory-path file are
   no longer bound by it; the relation itself stays for every other recorded value.
7. **Readers.** `tests/test_runtime_execution_contract.py`: constants for the two-commit rule, the
   executable-resolution paragraph, the daemon paragraph and the closeout, each read separately by
   `delegated_execution_defects` or a sibling; the relation-4 exception read beside
   `step_four_relation_reading`. `tests/test_lightweight_contract.py`: `gated_commit_defects` over all
   three files in the style of `gate_repetition_defects`, plus the source's own `OP-02` reading kept
   verbatim as a test so the observable and the reader cannot drift.

#### Scope
- Files: `references/runtime-execution.md`, `references/worker-execution-protocol.md`, `references/review-lifecycle.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `IMPL-2`'s reading returns `files_forbidding_a_commit_while_foreign_work_is_staged: 3` and `IMPL-3`'s returns `section_names_which_binary_to_launch: True`, controls unchanged
- [ ] `delegated_execution_defects(references/runtime-execution.md)` returns `[]`, and removing any one of the four new clauses returns a defect naming it
- [ ] `gated_commit_defects` returns `[]` on the three files and a defect naming the file when the sentence is removed from any one of them
- [ ] `gate_repetition_defects` still returns `[]`
- [ ] `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract` exits 0
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- No existing reader literal is removed or reworded; every new rule is an addition beside the sentence it qualifies.
- The 322-byte sentence is byte-identical in all three files, em dashes U+2014, ASCII apostrophe.
- `start-impl/SKILL.md`, `impl-verify/SKILL.md` and `impl-guide/SKILL.md` stay under the 43,900 B payload target; the deep-read measured 5,000+ B of headroom on each, and the byte deltas are `IMPL-5`'s to re-record, not this card's to type.
- The worker-execution-protocol edit does not touch its `## Stable launch prefix` digest section; the canonical protocol digest changes and `context_packet.py full-prefix` re-emits it, which is the designed behaviour and not a defect.

#### Test scenarios
- **Unit:** each new clause reader reddens on its clause alone, as the second DoD bullet states.
- **Unit:** `gated_commit_defects` on a copy with the sentence deleted from `impl-verify/SKILL.md` only names that file.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5
- Blocks: IMPL-7

---

### IMPL-7: Four readers that misread compliant reports are repaired; no boundary moves

**Source:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-01
**Severity/Priority:** critical
**Workstream:** E — the two red modules
**Wave:** 5
**Reasoning tier:** high
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`

#### Context

All 15 failing methods across the two operator-reserved modules were classified by ancestry: every
offending artifact's adding commit is **after** the rule it violates — the latest rule commit is
`5782123` (2026-09-03 22:49), the earliest offender is `cbc3dec` (2026-09-04 02:08). So no boundary
is mis-scoped, and moving any `*_RULE_COMMIT` forward would be a baseline in exactly the sense
`CLAUDE.md` forbids, and would additionally break each rule's paired `PRE_RULE_*_FLOOR`. **This card
changes no boundary constant and adds no exception.**

Four of the fifteen are nonetheless false positives — the artifact is complete and the reader's regex
or vocabulary is wrong — and repairing a reader that misreads a compliant artifact is neither
widening nor a baseline: the subject set is untouched, the boundary is untouched, and each repair is
defended by a unit test on a synthetic fixture. The module's own operational definition is on record:
a boundary is a correction when its parent commit would strand nothing, a baseline the moment it is
moved past a violating artifact.

#### Reading at guide time

`python3 -c "import subprocess;r=subprocess.run(['python3','-m','unittest','tests.test_report_content_contract'],capture_output=True,text=True);print(sum(1 for line in (r.stdout+r.stderr).splitlines() if line.startswith('FAIL:') and '20260904-0424' in line))"` — run from the repository root.

Value at emission: `2` — the source's own reading, over the superseded `…-0424.md`; that report's two failures are class (i-a) real defects of an immutable artifact and this card does **not** move them. The card's own effect is on the four (i-b) readers, measured as the four named tests going green on the current tree.

#### What to do

1. `CONFIRMATION_CLAIM` — add the missing left boundary so a claim word inside a longer token is not a claim.
2. `installation_field_errors` — match the first `tracked N; agent N` segment rather than requiring whole-field equality.
3. `REQUIRED_REPORT_ARTIFACT` — skip a guide step that is conditional on its face.
4. `NO_BASELINE_VALUE` — admit `absent` to the vocabulary.
Each with a `@gate_scope(STAGED_ARTIFACT_SCOPE)` unit test on a synthetic fixture that is green after and red before. Every `*_RULE_COMMIT`, every `PRE_RULE_*_FLOOR` and every `*_EXCEPTIONS` constant is byte-identical before and after. The eight methods that stay red are real defects of immutable artifacts and are the operator's decision, listed in this guide's Handoff for `guide-me`.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The four named tests are green on the current tree and each has a synthetic-fixture unit test that is red on the pre-change reader
- [ ] `grep -c '_RULE_COMMIT = ' tests/test_report_content_contract.py` and the value of every such constant are unchanged; `git diff` shows no change to any `*_EXCEPTIONS` or `PRE_RULE_*_FLOOR`
- [ ] The remaining red count in the module is exactly the eight class (i-a)/(i-c) methods the deep-read enumerated, each still naming an immutable artifact
- [ ] `tests.test_gate_reader_scope_contract` gains no defect from this guide — every card touching a gate-reader module carries its `Gate reader:` field
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A reader repair that turns a real class (i-a) defect green is a silencing and is a defect of this card; the eight-method residual is the control.
- `rule_module_boundary()` moves to the last commit that touches this module; this card is the last such commit in the round, so the settled/unsettled split is measured once, on the final state.

#### Test scenarios
- **Unit:** each of the four repairs, red on the old reader over a synthetic compliant fixture, green on the new one, and still red over a synthetic defective fixture.
- **Integration:** `python3 tools/concurrent_test_run.py` reports exactly two failing modules and the residual method set inside them matches the enumeration.

#### Dependencies
- Blocked by: IMPL-6
- Blocks: IMPL-8

---

### IMPL-8: The recurrence gate counts attempts, the paperwork gate gets its own name, and a ratification holds

**Source:** docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-01
**Severity/Priority:** critical
**Workstream:** E — the two red modules
**Wave:** 5
**Reasoning tier:** high
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 2768 tests in 393.6s across 56 modules (2 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b4b2ab51990d501fca2546b966a9888857e9e80`

#### Context

`impl-guide/SKILL.md:183`: *"A round that recorded the subject as prose and declined to card it
consumed a cycle too, and counts."* The rule counts non-attempts, arms 1 and 2 count all history,
nothing clears the count, and arm 3 measures a different pathology under the same verdict. It fired
on this cycle's *unplanned IV rows* subject with six prior cycles of which none was an attempt. The
operator's definition — convergence measures work tried and not landing, never work nobody tried —
is the finding, and its four parts are the card: attempts only; a cycle that closed its own findings
is converged; paperwork spinning is its own gate with its own question; a ratification holds until
the attempted count grows.

A sixth enumerated gate, not two verdicts inside the fifth: `tests/test_continuous_mode_contract.py:109`
`GATE_DISPOSITIONS = frozenset({"defers", "stops"})` gives a row exactly one disposition and one
default, and the two questions' safe answers differ — non-convergence has no holdable default
(un-carded, the ref blocks the floor and the run walks the whole bound doing nothing about it), while
paperwork spinning's default *is* the correction (write nothing more about it). Splitting is the
only shape the existing reader can express. `references/goal-loop.md`'s condition fence has **one
character** of headroom (template 3886, filled 3998, bound 4000), so the gate token added there
needs a ≥9-character trim elsewhere in the same string.

#### Reading at guide time

`python3 -c "import pathlib,re;t=pathlib.Path('impl-guide/SKILL.md').read_text();sec=t[t.index('7. **Count the cycles'):t.index('### Step 2')];print({'counts_a_round_that_declined_to_card':'declined to card it consumed' in sec,'mentions_a_window_or_reset':bool(re.search(r'since the last|reset|window',sec,re.I)),'mentions_convergence_clearing_it':bool(re.search(r'converg\w+[^.]{0,80}(clear|reset|retire)',sec,re.I)),'control_the_section_was_found':len(sec)>800})"` — run from the repository root. proxy: the literal stands for the rule admitting a non-attempt, each alternation for the corresponding rule being stated in that section; negative control: `control_the_section_was_found` must be `True`.

Value at emission: `{'counts_a_round_that_declined_to_card': True, 'mentions_a_window_or_reset': False, 'mentions_convergence_clearing_it': False, 'control_the_section_was_found': True}`

#### What to do

1. **`impl-guide/SKILL.md` Step 1 items 7–9.** Replace item 7 with the attempted-count rule the
   deep-read drafted — keeping the opener stem `Count the cycles this finding's subject` so
   `RECURRENCE_ITEM_OPENER` and the source's own slice anchor keep working — with the four parts
   stated in that order and the ratification recorded as `ratified at attempted={N}` in the guide's
   triage notes. Insert item 8, the paperwork gate, with its own name, its own two-consecutive
   threshold, its own question and its self-clearing rule; renumber the old 8 and 9.
2. **`review-cycle/SKILL.md`.** `five cycle-governance gates` → six at `:42`; the enumerated gate
   list, the `## Operator gates` table, `### 5. Subject recurrence`, and the continuous-mode summary
   sentence gain the sixth gate; the non-converging row's text says the stop is per attempt, not per
   round.
3. **`references/continuous-mode.md` `## Operator gates in continuous mode`.** `non-converging
   subject` keeps `stops`, with its reason cell rewritten: the honest reason is that the un-carded
   default makes `floor met` unreachable, not that "continuing is the expensive act" — and the stop
   fires once per further attempt, not at the start of every round. `paperwork spinning` `defers`,
   default `no further guide, card or report is written for this subject; every other subject
   proceeds`. The summary becomes five defer and one stops.
4. **`references/goal-loop.md`** condition string: the sixth gate's token, and a ≥9-character trim
   that keeps every other token verbatim. **`guide-me/SKILL.md:26`**: the gate count.
5. **Readers.** `tests/test_report_content_contract.py`: `RECURRENCE_TRIAGE_CLAIMS` and the
   threshold wording constants follow the new text and a `paperwork_item()` slice joins
   `triage_item()`; `tests/test_continuous_mode_contract.py`: the gate table reads six rows, five
   `defers` one `stops`; `tests/test_goal_loop_contract.py`: the fence bound still holds.

#### Scope
- Files: `impl-guide/SKILL.md`, `review-cycle/SKILL.md`, `references/continuous-mode.md`, `references/goal-loop.md`, `guide-me/SKILL.md`, `tests/test_report_content_contract.py`, `tests/test_continuous_mode_contract.py`, `tests/test_goal_loop_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The card's own reading returns `counts_a_round_that_declined_to_card: False`, `mentions_a_window_or_reset: True`, `mentions_convergence_clearing_it: True`, control unchanged
- [ ] A test drives the new rule over this cycle's own lineage table (in this guide's Step 1.7 section) and returns zero attempted cycles for the red-module subject and two for the writer-evidence subject
- [ ] `tests/test_continuous_mode_contract.py` reads six gates, exactly one `stops`
- [ ] The filled `references/goal-loop.md` condition string stays under 4000 characters, asserted by the existing test
- [ ] `python3 -m unittest tests.test_report_content_contract tests.test_continuous_mode_contract tests.test_goal_loop_contract tests.test_review_cycle_phase_contract` exits 0 apart from the eight residual methods `IMPL-7` enumerates
- [ ] `python3 tools/skill_payload_budget.py` exits 0
- [ ] Existing tests pass
- [ ] New tests cover the change
- [ ] Linting / CI passes

#### Edge cases
- A subject with zero attempted cycles can still fire the paperwork gate, and that gate defers — the run does not stop on a subject nobody attempted.
- A ratification recorded at `attempted={N}` is silent while the count is `{N}` and fires again at `{N}+1`; nothing expires it on a clock.
- The opener stem of item 7 is unchanged, so the source finding's own `Read how` slice still finds the section.

#### Test scenarios
- **Unit:** the lineage-table test above, both subjects, both counts.
- **Unit:** `GATE_DISPOSITIONS` reader accepts the six-row table and rejects a row with both words.
- **Integration:** `python3 tools/concurrent_test_run.py` reports no failing module beyond the two operator-reserved ones, with the residual inside them unchanged from `IMPL-7`.

#### Dependencies
- Blocked by: IMPL-7
- Blocks: nothing

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Every wave is **one
delegated Codex agent** in a detached worktree cut at the current head, running its cards in
sequence, at tier `high`. The orchestrator integrates each wave in the **two-commit shape** this
guide's own `IMPL-1` establishes: the writer's captured bytes committed verbatim as their own
commit, then the orchestrator's re-measurement repairs and that wave's records as the integration
writer's commit, captured with `--expected-base` set to the verbatim commit. From wave 2 on, the
wave gate runs on wave 1's delivered generator. All five waves stay inside this guide's initial
`/start-impl` attempt — round 4 of the cycle's bound of 5.

**Integration step, every wave, never a card:** after the writer's verbatim commit, run
`python3 tools/context_budget_rerecord.py apply` (from wave 3 on, when the tool exists) before the
whole-tree run, and `check` immediately before the integration commit — the `F-07` sequence made
cheap. **No wave removes `claude-skills-codex-r2` or `-r3`**; their disposition is an operator item.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: provenance and admission, code only** — IMPL-1, IMPL-2 — files: `tools/round_evidence.py`, `tools/worker_terminal_record.py`, `tools/protected_runtime_record.py`, `tools/lifecycle_gate_dispatch.py`, `references/finding_guard.py`, `tests/test_round_evidence.py`, `tests/test_worker_terminal_record.py`, `tests/test_protected_runtime_record.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_finding_guard.py` — complexity: XL — reasoning: high

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: dependency — `IMPL-3` and `IMPL-4` are `Blocked by` `IMPL-1`, whose `declare` must record the executed argv the launcher of `IMPL-3` captures
- **Agent 2 — Workstream B: the delegated launch** — IMPL-3, IMPL-4 — files: `tools/codex`, `tools/codex_thread.py`, `tools/launch_preconditions.py`, `tools/round_evidence.py`, `tools/tier_honouring.py`, `.claude/settings.json`, `pyproject.toml`, `tests/test_codex_thread.py`, `tests/test_lightweight_contract.py`, `tests/test_launch_preconditions.py`, `tests/test_tier_honouring.py` — complexity: L — reasoning: high

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: records a measurement over another card's bytes — `IMPL-5`'s idempotence test measures the fixture against the tree, which stays true only while no mandatory-path Markdown has moved, so it lands before wave 4 and after every code wave
- **Agent 3 — Workstream C: bookkeeping** — IMPL-5 — files: `tools/context_budget_rerecord.py`, `tests/test_context_budget_rerecord.py`, `pyproject.toml` — complexity: L — reasoning: high

### Guide execution wave 4 (sequential; after wave 3)
- Relation forced by: a card's test reads a file it does not own — `IMPL-6`'s reader constants read every mechanism waves 1–3 delivered, and its prose documents shapes that must already exist in code; and file ownership — `tests/test_lightweight_contract.py` is written by wave 2 and again here
- **Agent 4 — Workstream D: the contract** — IMPL-6 — files: `references/runtime-execution.md`, `references/worker-execution-protocol.md`, `references/review-lifecycle.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_lightweight_contract.py` — complexity: L — reasoning: high

### Guide execution wave 5 (sequential; after wave 4)
- Relation forced by: file ownership — `impl-guide/SKILL.md` is written by wave 4 and again by `IMPL-8`, and `tests/test_report_content_contract.py` is written by both cards here, whose `rule_module_boundary()` must be measured once on the final state
- **Agent 5 — Workstream E: the two red modules** — IMPL-7, IMPL-8 — files: `impl-guide/SKILL.md`, `review-cycle/SKILL.md`, `references/continuous-mode.md`, `references/goal-loop.md`, `guide-me/SKILL.md`, `tests/test_report_content_contract.py`, `tests/test_continuous_mode_contract.py`, `tests/test_goal_loop_contract.py` — complexity: L — reasoning: high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 2 | XL | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 2 | L | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | L | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 | 1 | L | high | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 5 | 1 | 2 | L | high | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

The three lane cells are the target repository's own declaration, read rather than invented:
`references/gate-depth.md` `## Admission and demotion` records that no gate point has earned a depth
below `full`.

## Handoff
- Source: `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md`
- Scope: `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-01`, `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-02`, `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-03`, `docs/audits/operator-findings-20260905-1225-convergence-provenance-and-the-binary.md#OP-04`, `docs/impl-guides/operator-findings-20260904-1408-failure-register-impl-guide-20260904-1435-impl-report-20260904-1805-verify-report-20260904-1855.md#IV-03`, `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md#IV-04`, `docs/impl-guides/operator-findings-20260904-0800-gate-readers-run-whole-impl-guide-20260904-0820-verify-report-20260904-1900.md#IV-09`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-01`, `docs/audits/operator-findings-20260904-0559-guards-that-look-alive.md#OP-03`
- State: `planned`
- Evidence: `112cf46` — all four source readings re-run verbatim at that commit return their emission values with every negative control passing; the five additional sources are open in `finding_guard.py open` at that commit. **Operator items this guide surfaces for `guide-me`, none of them carded:** the eight real defects of immutable artifacts that stay red after `IMPL-7`; the disposition of the retained worktrees `claude-skills-codex-r2` and `-r3` once their bytes are secured; whether the `D-07` bypass is needed for this round's own verification or the repaired mechanism admits it; a version bump for a round that changes the delegated grant shape, the round shape and the gate count.
- Next: `/start-impl docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330.md`
