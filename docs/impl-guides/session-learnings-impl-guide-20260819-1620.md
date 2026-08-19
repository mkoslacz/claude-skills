# Implementation Guide — what this session repeated, and the two skills that would catch it

**Toolkit version:** 9.0.0
**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md`
**Source:** `docs/audits/operator-findings-20260819-1440-session-learnings-skills.md`
**Generated:** 2026-08-19 16:20:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235-goal.md`
**First guide:** `docs/impl-guides/v11-v12-kept-backlog-impl-guide-20260818-2235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-2235.md`

## Scope

Nineteen cards: seventeen from the session-waste analysis, two creating the `session-learnings` and
`ingest-learnings` skills. Every one was re-confirmed `still_live: true` against HEAD by a grounding
pass after the reports were written.

## This round is sequential, and that is a property of the work

Every previous round in this cycle partitioned into eight to eleven file-disjoint workstreams and
cherry-picked with zero conflicts. **This one does not partition at all.** The card↔file graph is
**one connected component across all nineteen cards**, and it stays one after removing the obvious
hubs:

| removed from the graph | components |
|---|---|
| nothing | **1** (19 cards) |
| the context-budget fixture | **1** (19 cards) |
| the fixture and both shared contract test modules | 2 — but one of them still has 16 cards |
| assigning each card to the owner of its primary file | 4 owners, **12 of 19 cards spill outside their owner** |

The hubs, measured: `tests/test_runtime_execution_contract.py` (11 cards),
`tests/test_skill_behaviour.py` (7), `start-impl/SKILL.md` (7), `references/runtime-execution.md` (6),
`tests/fixtures/skill-behaviour/context-budget.json` (6), `references/review-lifecycle.md` (4),
`impl-verify/SKILL.md` (4).

That is unsurprising once stated: seventeen of these findings came out of one analysis of one
toolkit's dispatch contracts, so they touch the same handful of files. Drawing eight parallel
workstreams here would be planning fiction that ends in cherry-pick conflicts.

So the round runs as **four sequential waves, one agent each**, and no two agents ever hold the same
file at the same time. Wave N+1 bases on wave N's committed head.

## The byte cascade belongs to the integrator, not to any agent

`tests/fixtures/skill-behaviour/context-budget.json` is in six cards' file lists and
`test_the_recorded_family_maximum_matches_a_live_remeasure` compares it **byte-exactly** against a
hardcoded history whose three records must form a contiguous chain. Six agents each editing it would
produce six mutually inconsistent cascades.

**No agent edits that fixture or `DELIVERY_REMEASUREMENT_HISTORY`.** Each reports its net byte delta
on every mandatory path it moved; the integrator performs the single cascade after the last wave and
re-measures. An agent that cannot fit its change without a re-floor reports that instead — this cycle
has paid for a trim over a ceiling four times, and workstream A of the previous round paid **+515 B
added against −515 B trimmed in the same file**, leaving every family maximum byte-identical.

## Three traps the grounding measured, which cost a round if met blind

- `verifier_whole_tree_claim()` in `tests/test_runtime_execution_contract.py` requires **exactly one**
  occurrence of `run whole, every time` in `impl-verify/SKILL.md` and **raises**, rather than fails,
  otherwise. The identical string is separately required verbatim in `start-impl/SKILL.md`. Rewording
  it on one side reddens the other.
- `ReMeasurementScopeGuardTests` pins two full sentences verbatim in **both** `impl-verify/SKILL.md`
  and `review-cycle/SKILL.md`; editing either moves up to four subTests.
- `test_selective_pass_never_scopes_the_global_checks` slices `impl-verify/SKILL.md` at
  `## REPORT FORMAT` and requires the sweep fragments **inside** that slice, so a new sentence must
  land before that heading.

---

### IMPL-01: `tools/launch_preconditions

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-02`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** high
**Complexity:** L
**Files:** `references/runtime-execution.md`, `tools/launch_preconditions.py`, `tests/test_launch_preconditions.py`, `tests/fixtures/skill-behaviour/context-budget.json`

#### Context

`tools/launch_preconditions.py` cannot tell a fabricated 40-hex base from a real divergent one:
both produce the identical `base mismatch: expected SHA, HEAD is SHA (clean-ancestor fast-forward
was not applicable or did not resolve it)` after SHA normalisation, measured in a scratch repo.
`references/runtime-execution.md` `## Mandatory HEAD precondition` step 1 still says only that the
orchestrator "names that commit in the prompt" — no clause requires the value be the verbatim
stdout of a command run in that turn, and none requires proving it resolves. The finding's
supporting claim is confirmed: `git rev-parse --verify 78657e3f8ac5a3c1e0e26f2b03e3f7f4ba6b02f7`
exits 0 and echoes the SHA in a repo that does not contain it, while `git cat-file -e
<sha>^{commit}` exits 128 with `fatal: Not a valid object name` on stderr (not silent — a
documented command must account for that). The card writes the prose rule into step 1, adds a
resolution branch to the tool with its own diagnostic, and repairs the existing test that
currently asserts the wrong classification.

#### Definition of done

- `references/runtime-execution.md` `## Mandatory HEAD precondition` step 1 states the expected
  base is the verbatim stdout of a `git rev-parse HEAD` run in the dispatching turn — pasted,
  never re-typed, never expanded from an abbreviation — and that it must be proved to resolve
  before dispatch.
- The same step records that `git rev-parse --verify <40-hex>` exits 0 on a nonexistent object
  (measured: exit 0, echoes the SHA) and is therefore not a resolution.
- `tools/launch_preconditions.py` emits a distinct diagnostic for an `--expected-base` that names
  no commit; the observable prints `diagnostics differ: True` with both exits still 1.
- New cases for the unresolvable base live in `MainCliInProcessTests` (in-process argv/stderr
  harness), not only in `ShippedEntryPointSubprocessTests` — a CLI exercised only through a real
  subprocess scores as uncovered against the `tools/*` 83% floor.
-
  `tests/test_launch_preconditions.py::MainCliInProcessTests::test_exits_nonzero_and_names_both_shas_on_a_divergent_mismatch`
  is re-pointed at a genuinely divergent resolvable commit (it uses `"0" * 40` today, which is an
  unresolvable object, not a divergent one) and `python3 -m unittest
  tests.test_launch_preconditions` is green.
- `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests` is
  green — exactly one numbered step still matches the pre-dispatch predicate `\bbefore
  launching\b[^.]{0,120}?\borchestrator\b` and exactly one carries `merge --ff-only`.
- `invocation_bytes('impl-guide')` is <= 96,000 B; if it exceeds 95,966 B,
  `tests/fixtures/skill-behaviour/context-budget.json` records the new
  `measured_max_skill`/`measured_max_bytes` with a rationale and `python3 -m unittest
  tests.test_skill_behaviour.ContextCostTests` is green.

#### Pattern to copy

`tools/launch_preconditions.py::resolve_head` — add the resolution branch there and let `main()`
classify, the same way `overlapping_paths` derives its breach set and `main()` prints it. For the
tests, copy `tests/test_launch_preconditions.py::MainCliInProcessTests` (`run_main` +
`redirect_stdout`/`redirect_stderr` around a direct `main(argv)` call), which is this repository's
answer to the measured `tools/probe_runner.py` coverage hole; keep the sibling
`ShippedEntryPointSubprocessTests` case too. For the prose …

#### Reading at guide time
```bash
python3 -c "import re,subprocess,tempfile;d=tempfile.mkdtemp();G=lambda *a:subprocess.run(['git','-C',d,'-c','user.email=a@b','-c','user.name=a',*a],capture_output=True,text=True,check=True);subprocess.run(['git','init','-q',d],check=True);G('commit','-q','--allow-empty','-m','A');a=G('rev-parse','HEAD').stdout.strip();G('checkout','-q','--orphan','other');G('commit','-q','--allow-empty','-m','B');b=G('rev-parse','HEAD').stdout.strip();G('checkout','-q',a);N=lambda s:re.sub(r'[0-9a-f]{7,40}','SHA',s);R=lambda x:subprocess.run(['python3','tools/launch_preconditions.py','--expected-base',x,'--root',d],capture_output=True,text=True);u=R('7'*40);v=R(b);print('unresolvable exit',u.returncode,'divergent exit',v.returncode,'diagnostics differ:',N(u.stderr)!=N(v.stderr))"
```

Measured 2026-08-19 on `96ec015`: `unresolvable exit 1 divergent exit 1 diagnostics differ: False`

#### Risks measured during planning

- MEASURED:
  `tests/test_launch_preconditions.py::MainCliInProcessTests::test_exits_nonzero_and_names_both_shas_on_a_divergent_mismatch`
  uses `bogus_base = "0" * 40` and asserts `"base mismatch" in err`. That SHA is unresolvable, not
  divergent — so the obvious fix reddens a test that is green today (verified: `python3 -m
  unittest …
- MEASURED: `test_the_head_precondition_prescribes_pre_dispatch_verification_and_recovery` asserts
  EXACTLY ONE numbered step matches `PRE_DISPATCH_STEP = re.compile(r'\bbefore
  launching\b[^.]{0,120}?\borchestrator\b', re.I)`. Appending sentences to step 1 is safe; adding
  a second numbered step that repeats "before launching ... orchestrator", or inserting more than
  120 …
- MEASURED byte gate: `references/runtime-execution.md` is on the mandatory path of impl-guide
  (95,916 B), impl-verify (95,175 B) and start-impl (92,512 B). Delivery's ceiling is 96,000 B and
  the fixture records the max as review-cycle at 95,966 B. So +51 B to this file makes impl-guide
  the new family max and reddens `test_the_recorded_family_maximum_matches_a_live_remeasure` (a …
- MEASURED: `git cat-file -e <sha>^{commit}` is not silent — it prints `fatal: Not a valid object
  name 78657e3f8ac5a3c1e0e26f2b03e3f7f4ba6b02f7^{commit}` to stderr and exits 128. A documented
  one-liner that presents it as a quiet existence check will surprise its reader.

---

### IMPL-02: The commit paragraph in `references/review-lifecycle

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-03`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** standard
**Complexity:** M
**Files:** `references/review-lifecycle.md`, `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`

#### Context

The commit paragraph in `references/review-lifecycle.md`'s `## Mandatory lossless check` section
(the one beginning "After a successful check, stage only the new lifecycle artifacts and commit
them before declaring the handoff durable") names only `finding_guard.py check` and no test gate —
confirmed on disk at HEAD, not from the injected copy. Every one of the six lifecycle skills cites
this file, so `impl-guide`, `review-cycle` and `merge-reviews` inherit the silence and invent a
full-suite run when they stage a guide, a Goal package or a decisions report. The already-carded
gate-economy OP-01 is IMPL-15 of
`docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md` and its Files line stops at
`start-impl/SKILL.md` / `impl-verify/SKILL.md` / `tests/test_runtime_execution_contract.py` /
`CLAUDE.md` — it never touches this file, so the gap survives its landing. The derived set is real
and I re-derived it: `grep -l tracked_markdown_records tests/*.py` returns 5 paths, of which
`tests/contract_support.py` defines the helper and is deliberately not named `test_*`, so
`unittest discover` never collects it; the four collectible modules are `test_goal_loop_contract`,
`test_lightweight_contract`, `test_report_content_contract`, `test_runtime_execution_contract`.

#### Definition of done

- The `## Mandatory lossless check` section of `references/review-lifecycle.md` states that
  staging a tracked lifecycle artifact of ANY role — source report, guide, Goal package, decisions
  report, implementation report, verification report — owes the derived markdown-reading test set
  rather than the whole suite, and names `grep -l tracked_markdown_records tests/*.py` as the
  derivation rather than listing module names.
- The same paragraph states that a path the grep returns which `unittest discover` cannot collect
  (`tests/contract_support.py`, not named `test_*`) is excluded — the identical carve-out IMPL-15
  of `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md` records as a measured
  risk.
- The staged-state rule itself is unchanged: the staged state remains the measurement state and
  the unstage-and-re-run-on-red path survives (the gate-economy report's own Boundary).
- A new test method beside `test_start_impl_stages_its_own_report_before_re_running_gates` in
  `tests/test_runtime_execution_contract.py` reads the section by heading and refuses (raises)
  when the heading no longer resolves, and pins the derivation clause and the exclusion clause on
  two separate assertions.
- `tests/fixtures/skill-behaviour/context-budget.json` re-records `measured_max_bytes` for ALL
  FOUR families that read this file — `review`, `delivery`, `experience`, `memory` — because
  `test_the_recorded_family_maximum_matches_a_live_remeasure` is byte-exact per family; MEASURED:
  a one-byte edit to this file reddens all four subtests.
- If the addition exceeds 34 B: `delivery`'s `ceiling_bytes` is raised with its written reason, a
  new labelled record is added to `DELIVERY_REMEASUREMENT_HISTORY` in
  `tests/test_skill_behaviour.py` plus its matching `*_remeasurement` key in the fixture, and BOTH
  `current_remeasure` and `delivery.latest_remeasurement_rationale` are rewritten to carry every
  retained transition and component (`delivery_remeasurement_rationale_defects` checks each …
- `python3 -m unittest tests.test_skill_behaviour tests.test_runtime_execution_contract
  tests.test_lightweight_contract tests.test_version_consistency` is green.
- `python3 references/finding_guard.py check --root . --base HEAD` exits 0.

#### Pattern to copy

`RuntimeExecutionContractTests.test_start_impl_stages_its_own_report_before_re_running_gates`
(tests/test_runtime_execution_contract.py) — whitespace-normalized read of the file, two sentences
pinned on separate assertions with the comment recording why one probe covering both is
insufficient. For the section-scoped read that refuses instead of returning empty, copy
`ManagedProbeWorkspaceContractTests.lifecycle_contract()` in the same module (it reads
`references/review-lifecycle.md` via `section_by_title` and …

#### Reading at guide time
```bash
python3 -c "import sys;sys.path.insert(0,'tests');from contract_support import section_body;import pathlib;b=section_body(pathlib.Path('references/review-lifecycle.md').read_text(encoding='utf-8'),'## Mandatory lossless check');print('staging rule present:', 'stage only the new lifecycle artifacts' in b, '- names the derived markdown test set:', 'tracked_markdown_records' in b)"
```

Measured 2026-08-19 on `96ec015`: `staging rule present: True - names the derived markdown test
set: False`

#### Risks measured during planning

- MEASURED — a ONE-BYTE edit to `references/review-lifecycle.md` reddens five subtests with no
  other change: `test_the_recorded_family_maximum_matches_a_live_remeasure` for `delivery`,
  `experience`, `memory` AND `review`, plus
  `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`. Probed in an
  isolated `git archive HEAD` copy by renaming one word in the …
- MEASURED — the binding family is `delivery` at 34 B of LIVE headroom (review-cycle 95,966 /
  ceiling 96,000), NOT `review` at 3,337 B. Recomputed with `invocation_bytes()` over every
  family: review 3,337, delivery 34, experience 11,922, memory 628. `impl-guide` is second at
  95,916 (84 B). A plausible 230 B paragraph pushed review-cycle to 96,196 and impl-guide to
  96,146, …
- MEASURED — `tests/test_skill_behaviour.py` hardcodes
  `DELIVERY_REMEASUREMENT_HISTORY['latest']['current_measured_max_bytes'] = 95_966` and
  `assertEqual(delivery['measured_max_skill'], 'review-cycle')`. Editing only the JSON fixture
  fails with `AssertionError: 96256 != 95966` — measured. The test module, not just the fixture,
  is in scope.
- MEASURED — the source report's own expected-effect command tests `'unittest' in t` over the
  WHOLE file. A fix that names `grep -l tracked_markdown_records tests/*.py` without ever spelling
  the word `unittest` leaves that reading at `False` — a false negative. Use the section-scoped
  observable above instead of the one recorded at emission.

---

### IMPL-03: `references/runtime-execution

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-04`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** standard
**Complexity:** M
**Files:** `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`

#### Context

`references/runtime-execution.md` still opens `## Mandatory HEAD precondition` with "Applies to
every mode, including the isolated one", still requires a pre-launch workspace verification that
cannot exist (the worktree is minted by the launch), and still prescribes `git -C <repo> rev-parse
HEAD` — one occurrence at line 245, confirmed by grep. The `## Isolated workspace` section
contains none of `ff-only`, `expected base` or `ancestor`, so the mode that actually needs the
fast-forward carries no base rule at all. `start-impl/SKILL.md` step 3 mirrors the impossible half
verbatim ("Verify each workspace's base before launch"). The card splits the base rule by mode:
the isolated branch states that the worktree is provisioned from a possibly-stale ref (30 of 54
agents in one session), that the ancestor fast-forward is the normal first step rather than an
exception, and that the reading is a plain `git rev-parse HEAD` inside the agent's own workspace —
`git -C` at the shared checkout being refused by the sandbox, and misleading if it were not.

#### Definition of done

- `references/runtime-execution.md` states the base rule per mode; the isolated branch says the
  worktree is provisioned from a possibly-stale ref (30 of 54 agents measured in one session) and
  that the ancestor fast-forward is the normal first step, not an exception.
- No section of `references/runtime-execution.md` instructs an agent to redirect git with `-C` at
  the shared checkout: `grep -c 'git -C' references/runtime-execution.md` returns 0, and the
  isolated branch says why (the isolated sandbox refuses it; unrefused it would report the
  orchestrator's HEAD and mask the staleness).
- The pre-launch workspace verification is gone for the isolated mode, and `start-impl/SKILL.md`
  step 3 no longer instructs the orchestrator to verify a workspace that does not exist until
  launch.
- `## Mandatory HEAD precondition` survives as a `## ` heading and still cites
  `tools/launch_preconditions.py`: `python3 -m unittest
  tests.test_skill_behaviour.RuntimeExecutionLaunchPreconditionsCitationTests` stays green (green
  today).
- A new assertion in `tests/test_runtime_execution_contract.py` fails if the isolated branch loses
  either half — staleness-is-normal, or the own-workspace reading — proved by a non-inert revert
  probe whose reddened set is recorded in the implementation report.
- Byte budget re-measured with `invocation_bytes()` at write time:
  `references/runtime-execution.md` net delta ≤ +50 B, or
  `tests/fixtures/skill-behaviour/context-budget.json` and `DELIVERY_REMEASUREMENT_HISTORY` in
  `tests/test_skill_behaviour.py` are re-recorded in the same commit (measured today: impl-guide
  95,916 B, review-cycle 95,966 B, delivery ceiling 96,000 B).
- `start-impl/SKILL.md` net delta ≤ +5 B or offset by a trim: `python3
  tools/skill_payload_budget.py` exits 0 (measured today 29,995 B against the 30,000 B target).
- The documented Python gate block runs green with the round's own report staged (`git add`), per
  the staged-state rule.

#### Pattern to copy

The file's own per-mode split is the shape: `## Isolated workspace` / `## Shared working
directory` / `## Single-agent sequential fallback` each already carry their own procedure, and `##
Shared working directory`'s numbered rules 1–5 are the exact list form for a per-mode rule set.
The executable half already exists and already takes a root:
`tools/launch_preconditions.py::resolve_head(root, expected_base)` implements precisely "clean
tree whose HEAD is an ancestor → `git merge --ff-only`, else stop", so the …

#### Reading at guide time
```bash
python3 -c "import sys;sys.path.insert(0,'.');from tests.contract_support import section_body;t=open('references/runtime-execution.md',encoding='utf-8').read();p=section_body(t,'## Mandatory HEAD precondition');i=section_body(t,'## Isolated workspace');print('precondition claims every mode:', 'Applies to every mode' in p, '/ redirects git with -C:', 'git -C' in p, '/ isolated section resolves its own base:', any(k in i for k in ('ff-only','expected base','ancestor')))"
```

Measured 2026-08-19 on `96ec015`: `precondition claims every mode: True / redirects git with -C:
True / isolated section resolves its own base: False`

#### Risks measured during planning

-
  `tests/test_skill_behaviour.py::RuntimeExecutionLaunchPreconditionsCitationTests::test_both_sections_cite_the_tool_by_exact_path`
  reads `section(text, '## Mandatory HEAD precondition')` and asserts it contains ``
  `tools/launch_preconditions.py` ``. Deleting the section instead of splitting it reddens two
  assertions that are correct today (measured green: 15/15 in …
- `learn-project/SKILL.md:114` carries the identical `git -C <repo> rev-parse HEAD` string, and
  `tests/test_project_context_contract.py:189` and `:192` pin it verbatim (`assertIn` plus a
  `first action.*git -C <repo> rev-parse HEAD.*mismatch.*stop` regex). Extending the fix to that
  file as "the same defect" reddens a test that is correct for a non-isolated discovery fan-out;
  the …
- Byte arithmetic measured, not assumed: `invocation_bytes` is a plain byte sum,
  `references/runtime-execution.md` sits on impl-guide / start-impl / impl-verify but not
  review-cycle. Growing it by >50 B flips the live delivery maximum from review-cycle (95,966 B)
  to impl-guide (95,916 B) and reddens both …
- `start-impl/SKILL.md` is 29,995 B against the 30,000 B payload target with no
  `TARGET_EXEMPTIONS` entry, so any net-positive edit to step 3 makes
  `tools/skill_payload_budget.py` exit 1.

---

### IMPL-04: `references/runtime-execution

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-05`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** standard
**Complexity:** M
**Files:** `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`

#### Context

`references/runtime-execution.md` `## Mandatory HEAD precondition` step 3 authorises a
fast-forward recovery but never spells the commands, so every wave prompt invented `git merge-base
--is-ancestor $(git rev-parse HEAD) <base>` and the isolated-worktree sandbox refused it 27 times
across 19 agents. Step 3 must give the three literal, substitution-free commands (`git status
--porcelain`, `git merge-base --is-ancestor HEAD <expected base>`, `git merge --ff-only <expected
base>`) plus one sentence that the sandbox refuses command substitution and `git -C`, and
`start-impl/SKILL.md` step 2 must cite that block as text to copy verbatim into the agent prompt.
Confirmed live: the string `--is-ancestor` appears nowhere in `references/runtime-execution.md`
(the whole section is 1,246 B, step 3 is 346 B).

#### Definition of done

- `references/runtime-execution.md` `## Mandatory HEAD precondition` step 3 names all three
  commands literally — `git status --porcelain`, `git merge-base --is-ancestor HEAD <expected
  base>`, `git merge --ff-only <expected base>` — as wrapped continuation prose inside ONE
  numbered step, never as sub-bullets: `ordered_steps()` on the edited section must still yield
  exactly one unit matching `merge\s+--ff-only` and exactly one matching …
- That same recovery step still matches all six live word assertions of
  `test_the_head_precondition_prescribes_pre_dispatch_verification_and_recovery`: `clean`,
  `ancestor`, `divergent`, `dirty`, `never`, and `stops?`.
- The section carries one sentence stating that inside an isolated worktree the sandbox refuses
  command substitution and `git -C`, so every command handed to an agent is plain and
  single-purpose; the section still contains `8c86eae` and `547,175 subagent tokens` and still
  cites `tools/launch_preconditions.py`.
- `start-impl/SKILL.md` step 2's `Each agent gets:` list gains one bullet citing that block as
  text to copy verbatim, written in the shape of the existing bullet `The commit rule for the
  resolved mode, taken verbatim from references/runtime-execution.md`.
- `python3 tools/skill_payload_budget.py` exits 0 — `start-impl/SKILL.md` is 29,995 B against the
  30,000 B target, so the added bullet is paid by an offsetting trim inside the same file, not by
  a new TARGET_EXEMPTIONS entry.
- `invocation_bytes('impl-guide')` stays at or below 95,966 B (`references/runtime-execution.md`
  grows by at most 49 B net, paid by a trim elsewhere in that file). If it cannot, the same card
  also re-records `tests/fixtures/skill-behaviour/context-budget.json` delivery
  `measured_max_bytes`/`measured_max_skill`/`ceiling_bytes` and changes the literal
  `assertEqual(delivery["measured_max_skill"], "review-cycle")` in
  `tests/test_skill_behaviour.py`.
- `RuntimeExecutionContractTests` gains two separately-probed assertions — one that step 3 spells
  the ancestor test substitution-free, one that the section carries the sandbox sentence — and
  each is proven by a non-inert revert probe recording the reddened set difference.
- `PATH=/usr/local/opt/node@22/bin:$PATH python3 -m unittest tests.test_runtime_execution_contract
  tests.test_skill_behaviour` is green — both modules, because the two suites read each other's
  files.

#### Pattern to copy

`tests/test_runtime_execution_contract.py::RuntimeExecutionContractTests::test_the_head_precondition_prescribes_pre_dispatch_verification_and_recovery`
(line 2238) — it already derives `ordered_steps(section_body(runtime_reference(), '## Mandatory
HEAD precondition'))` and probes each half on its own assertion; extend it rather than adding a
second reader of that section. For the prose shape itself, copy
`references/runtime-execution.md:186-195`, the `> ` blockquote commit rule under `## Isolated
workspace`: …

#### Reading at guide time
```bash
python3 -c "import pathlib;t=pathlib.Path('references/runtime-execution.md').read_text(encoding='utf-8').lower();print('spells the ancestor test:', '--is-ancestor' in t, '; warns the sandbox refuses command substitution:', any(p in t for p in ('command substitution','substitution-free')))"
```

Measured 2026-08-19 on `96ec015`: `spells the ancestor test: False ; warns the sandbox refuses
command substitution: False`

#### Risks measured during planning

- MEASURED TRAP: writing the three commands as sub-bullets under step 3 reddens the existing
  contract test. `MARKDOWN_LIST_ITEM = ^\s*(?:\d+\.|[-*])\s+` starts a new instruction unit on an
  indented `-`, so `merge --ff-only` leaves the numbered step. I ran the live helpers on a
  sub-bullet draft: `numbered steps: 3, recovery matches: 0, pre-dispatch matches: 1` — failing
  `exactly …
- MEASURED BUDGET: `references/runtime-execution.md` has only 49 B of net growth before
  `impl-guide` (95,916 B) overtakes `review-cycle` (95,966 B) as the delivery family maximum —
  which reddens `test_the_recorded_family_maximum_matches_a_live_remeasure` on
  `measured_max_skill` and the hardcoded `assertEqual(delivery["measured_max_skill"],
  "review-cycle")` in …
- MEASURED BUDGET: `start-impl/SKILL.md` is 29,995 B against the 30,000 B target and
  `tools/skill_payload_budget.py` returns 1 on over-target. Ten test modules read that file
  (test_lightweight_contract, test_finding_guard, test_review_cycle_change_brief_contract,
  test_foreign_repo_gate, test_report_content_contract, test_goal_loop_contract,
  test_runtime_execution_contract, …
- COLLISION: `#OP-04` of the same report rewrites steps 1-2 of this same 1,246 B section (the
  pre-launch verify and the `git -C` command), and `#OP-02` adds base resolution to it. Three
  cards editing one block will conflict unless they are merged into one card or assigned to one
  agent.

---

### IMPL-05: The single card template in `impl-guide/SKILL

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-07`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** high
**Complexity:** M
**Files:** `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`

#### Context

The single card template in `impl-guide/SKILL.md` `## IMPLEMENTATION CARD FORMAT` defines six
metadata fields (`Source`, `Severity/Priority`, `Workstream`, `Reasoning tier`, `Starting
profile`, `Requires`) and seven `####` sections, none of which carries the source finding's own
reading command. The shape the fix should adopt already exists in the wild rather than needing
invention: five committed guides (`delivery-chain-live-...-1109`, `v11-v12-backlog-iv2-...-0528`,
`v11-v12-backlog-iv3-...-0723`, `v11-v12-kept-backlog-...-2235`, and the `...-0314` re-plan)
invented a `#### Reading at guide time` subsection holding a fenced command plus a `Measured
{date} on \`{sha}\`: \`{output}\`` line. The card promotes that de-facto shape into the template
as a mandatory slot and adds the companion rule to `start-impl`'s step-2 launch brief. Both target
files sit at their gates, which is the real difficulty.

#### Definition of done

- The one card-template block in `impl-guide/SKILL.md` `## IMPLEMENTATION CARD FORMAT` carries a
  new mandatory slot for the source finding's own `## Expected effects` reading command and its
  value at emission, with an explicit literal for the no-row case; the observable's `card template
  fields:` list gains exactly one entry (or `sections:` gains exactly one, if implemented as the
  `#### Reading at guide time` subsection the five committed guides …
- The same section states that a card's `#### Context` may not assert a measurement the card
  carries no command for.
- `start-impl/SKILL.md`'s step-2 `Each agent gets:` list gains the companion rule that nothing
  measured reaches a launched agent unless the committed guide carries it, and the list still
  names `references/untrusted-content.md`.
- No new ```markdown fence is introduced in impl-guide/start-impl/impl-verify: `python3 -m
  unittest tests.test_lightweight_contract.DocumentedTemplateTests` is green (`collect_templates`
  requires every markdown block in those three skills to match exactly one `TEMPLATE_MARKERS`
  role).
- `python3 tools/skill_payload_budget.py` exits 0 with no new `TARGET_EXEMPTIONS` entry —
  impl-guide/SKILL.md and start-impl/SKILL.md both stay <= 30,000 B (today 29,882 B and 29,995 B).
- `python3 -m unittest tests.test_runtime_execution_contract tests.test_lightweight_contract
  tests.test_skill_behaviour.ContextCostTests` is green; if `invocation_bytes('impl-guide')`
  exceeds 95,966 B the context-budget fixture records the new
  `measured_max_skill`/`measured_max_bytes` with its rationale.
- A contract assertion fails when the template loses the new slot, proven by a revert probe whose
  reddened set is recorded (integrator-run, per `tools/probe_runner.py`).

#### Pattern to copy

Two, and they compose. (1) The de-facto content shape: `#### Reading at guide time` as used in
`docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md` — a fenced command followed by
`Measured 2026-08-19 on \`0b746e5\`: \`{output}\``; `git grep -l 'Reading at guide time' --
docs/impl-guides` lists all five precedents. (2) The guard shape:
`tests/test_runtime_execution_contract.py::RuntimeExecutionContractTests::test_promoted_guide_with_zero_standard_cards_keeps_global_profile`,
which locates the single …

#### Reading at guide time
```bash
python3 -c "import re,pathlib;t=pathlib.Path('impl-guide/SKILL.md').read_text(encoding='utf-8');s=t[t.index('## IMPLEMENTATION CARD FORMAT'):];b=s.split(chr(96)*3)[1];print('card template fields:',re.findall(r'^\*\*([^:*]+):\*\*',b,re.M),'sections:',re.findall(r'^#### (.+)$',b,re.M))"
```

Measured 2026-08-19 on `96ec015`: `card template fields: ['Source', 'Severity/Priority',
'Workstream', 'Reasoning tier', 'Starting profile', 'Requires'] sections: ['Context', 'What to
do', 'Scope', 'Definition of Done', 'Edge cases', 'Test scenarios', 'Dependencies']`

#### Risks measured during planning

- MEASURED byte gate on impl-guide/SKILL.md, and it binds before the payload gate: live
  `invocation_bytes('impl-guide')` is 95,916 B against a delivery ceiling of 96,000 B and a
  fixture-recorded max of 95,966 B (review-cycle). +51 B makes impl-guide the new family max and
  reddens the byte-exact `test_the_recorded_family_maximum_matches_a_live_remeasure`; +85 B
  breaches the …
- MEASURED payload gate on start-impl/SKILL.md: 29,995 B against the 30,000 B target — 5 B of
  headroom. `tools/skill_payload_budget.py` returns 1 for any non-exempt over-target skill. A
  `TARGET_EXEMPTIONS` waiver is possible but its reason must open with a thousands-separated `N B`
  figure (`_FIGURE_RE`) that `stale_exemptions` re-checks against the live measurement, so it …
- MEASURED collision: OP-17 also edits start-impl/SKILL.md and faces the same 5 B. If both are
  carded in one round they must coordinate one trim, or the second agent to land reddens the
  payload gate for the first.
- MEASURED: `DocumentedTemplateTests.collect_templates` asserts every ```markdown fence in
  impl-guide/start-impl/impl-verify matches exactly one `TEMPLATE_MARKERS` role and that the roles
  are unique. Adding a NEW markdown fence to illustrate the slot reddens it; edit the existing
  card block in place.

---

### IMPL-06: `references/runtime-execution

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-08`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** high
**Complexity:** L
**Files:** `references/runtime-execution.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`

#### Context

`references/runtime-execution.md`'s `## Step 3 — choose the workspace mode` section is a three-row
table plus a "Never fake isolation" paragraph, all of it reasoning about guide execution agents
and "Who commits"; the word `verif` does not occur anywhere in its body (measured: 0). Nothing
there or in `impl-verify/SKILL.md` says a verification dispatch is also bound by the mode.
`impl-verify/SKILL.md:487` mandates "Stage this report (`git add`) and run the full test suite
once, with it staged — the staged state is the measurement state", which makes the checkout's
index the measurement state, and no sentence in that file mentions a concurrent, sibling or peer
verifier (measured: none of `another verification`, `sibling verification`, `concurrent
verification`, `peer verifier` occurs). Both halves of the finding's named change are therefore
still absent at HEAD.

#### Definition of done

- The body of `## Step 3 — choose the workspace mode` in `references/runtime-execution.md` (text
  placed after the table and before `## Isolated workspace`, so `section_body()` reads it as Step
  3) states that the workspace-mode decision binds every parallel dispatch, verification included;
  that a verification's mandated staged re-run makes the checkout's index its measurement state;
  that two `/impl-verify` agents may never share one checkout; and …
- `impl-verify/SKILL.md`'s staged-run paragraph states that a staged artifact the verifier did not
  write means the staged run is measuring someone else's index, and names what to do about it.
- A new method in `RuntimeExecutionContractTests` (tests/test_runtime_execution_contract.py)
  asserts the Step 3 body carries the verification-dispatch clause, in the shape of its sibling
  `test_the_shared_directory_path_is_a_first_class_option` — `section_body(reference, '## Step 3 —
  choose the workspace mode')` and one assertion per load-bearing half.
- `wc -c impl-verify/SKILL.md` is <= 29,928 (net-neutral or shrinking) and `python3
  tools/skill_payload_budget.py; echo EXIT=$?` prints `EXIT=0` with `impl-verify` not in
  `over-target`.
- The delivery context budget is reconciled: `tests/fixtures/skill-behaviour/context-budget.json`
  records the new `measured_max_bytes` and, when `impl-guide` overtakes `review-cycle`, the new
  `measured_max_skill`; `tests/test_skill_behaviour.py`'s `DELIVERY_REMEASUREMENT_HISTORY` gains a
  labelled record (previous/current/delta/component_deltas, delta == current - previous ==
  sum(components)) with its fixture key wired into the `records` dict, the …
- `python3 -m unittest tests.test_runtime_execution_contract tests.test_skill_behaviour
  tests.test_skill_payload_budget` is green.
- `python3 references/finding_guard.py check --root . --base HEAD` exits 0.

#### Pattern to copy

`RuntimeExecutionContractTests.test_the_shared_directory_path_is_a_first_class_option`
(tests/test_runtime_execution_contract.py:2221) — `section_body(reference, '## Shared working
directory')` then one `assertIn` per load-bearing half, with a comment saying why each half must
survive an edit. `RUNTIME_REFERENCE_SECTIONS` at line 66 already carries the Step 3 heading, so
the section is an established anchor rather than a new one.

#### Reading at guide time
```bash
python3 -c "import sys,pathlib;sys.path.insert(0,'tests');from contract_support import section_body;s=section_body(pathlib.Path('references/runtime-execution.md').read_text(encoding='utf-8'),'## Step 3 — choose the workspace mode');v=' '.join(pathlib.Path('impl-verify/SKILL.md').read_text(encoding='utf-8').split()).lower();print('Step 3 reaches verification dispatch:', 'verif' in s.lower(), '- impl-verify staging rule knows about a concurrent verifier:', any(k in v for k in ('another verification','sibling verification','concurrent verification','peer verifier')))"
```

Measured 2026-08-19 on `96ec015`: `Step 3 reaches verification dispatch: False - impl-verify
staging rule knows about a concurrent verifier: False`

#### Risks measured during planning

- MEASURED — a 340 B addition to Step 3 puts `impl-guide` at 96,256 B against the 96,000 B
  `delivery` ceiling: `test_no_invocation_exceeds_its_family_ceiling` (family='delivery',
  skill='impl-guide') fails, and `impl-guide` overtakes `review-cycle` (95,966) as the family
  maximum so `test_the_recorded_family_maximum_matches_a_live_remeasure` (family='delivery') fails
  on both the …
- MEASURED — correcting the JSON fixture alone is not enough: setting `measured_max_bytes=96256` /
  `measured_max_skill='impl-guide'` then fails
  `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` with
  `AssertionError: 96256 != 95966`, because `DELIVERY_REMEASUREMENT_HISTORY` and
  `assertEqual(delivery['measured_max_skill'], 'review-cycle')` are hardcoded …
- MEASURED — `impl-verify/SKILL.md` is 29,928 B with 72 B to the 30,000 B target, and the one
  named trim (` — that cost is paid on failure, not on every\nsuccess.`, 56 B, verified present)
  is ALREADY CLAIMED by IMPL-15 of
  `docs/impl-guides/delivery-chain-live-impl-guide-20260819-1109.md`. A third claimant exists:
  `#OP-01` of this same report (critical) edits the "regression …
- MEASURED, and a false alarm worth recording: `standard_retry_ladders()` in the same test module
  flags "runtime-specific standard/default routing outside its canonical advisory ladder" for text
  inserted at the Step 3 boundary. The candidate wording above did NOT trip it — `python3 -m
  unittest tests.test_runtime_execution_contract` stayed green with the 340 B paragraph in place.
  …

---

### IMPL-07: `impl-guide/SKILL

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-09`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** standard
**Complexity:** M
**Files:** `impl-guide/SKILL.md`, `tests/test_runtime_execution_contract.py`

#### Context

`impl-guide/SKILL.md` Step 4 still orders composition tier-first: the heading reads "Compose guide
execution waves by tier and start profile, then split by file ownership", rule 1 groups by
(`Reasoning tier`, `Starting profile`) "one combination per guide execution wave, cheapest first",
and rule 2 only then splits by file ownership. Measured on the live text: `file ownership` appears
after `Reasoning tier` in the composition region, and that region names none of `per-agent`,
`session-wide` or `launch call`. Because waves are strictly serial and each boundary costs a
full-suite orchestrator gate, an independent card is serialized behind a boundary that buys
nothing on a runtime whose launch call already carries per-agent model and effort selectors —
which `references/runtime-execution.md` Step 1 already enumerates per call (Claude Code's
`Workflow`: per-agent `model` **and** `effort`). The card makes the grouping key conditional and
carries Step 4's own cost sentence into the wave-split decision.

#### Definition of done

- `impl-guide/SKILL.md` Step 4 composes by file ownership and the dependency graph first; tier and
  start profile are per-agent attributes wherever the resolved launch call carries a per-agent
  model/effort selector, and only a call with one session-wide tier makes a tier change a wave
  boundary.
- The rule cites `references/runtime-execution.md` Step 1 as the place that already records which
  selectors the chosen call carries; no new enumeration is added to the adapter.
- Step 4's own cost sentence — "one more serialization point and one more orchestrator gate pass"
  — is stated in the wave-split decision, so a plan that adds a tier-only wave says what that
  boundary costs.
- The one-tier-per-agent-line rule is unweakened: "A bare tier range or mixed start profile in an
  agent line is a plan defect, not a notation" survives, and
  `test_the_planner_costs_a_kept_bundle_in_wave_boundaries` (including "may **not** cite file
  ownership as the reason") stays green.
-
  `tests/test_runtime_execution_contract.py::ExecutionPlanTierTests::test_the_planner_composes_execution_waves_by_tier_then_by_ownership`
  is rewritten to assert the conditional rule in both directions (per-agent-selector call → tier
  is not a boundary; session-wide-tier call → it is), not deleted; a revert probe records the
  reddened set for each branch.
- `impl-guide/SKILL.md` stays ≤ 30,000 B (`python3 tools/skill_payload_budget.py` exits 0;
  measured today 29,882 B), and if it grows past 95,966 B on the delivery mandatory path the
  context-budget fixture and `DELIVERY_REMEASUREMENT_HISTORY` are re-recorded in the same commit.
- The documented Python gate block runs green with the round's own report staged.

#### Pattern to copy

Two shapes already in the tree. (1) The conditional-on-the-launch-call rule already exists one
file over: `references/runtime-execution.md` Step 1 records, per call, whether it accepts a
per-agent model selector and a per-agent reasoning-effort selector, and already says "The choice
of call is itself a tier-resolution lever" — the Step 4 rule cites that record rather than
re-deriving it. (2) On the test side,
`ExecutionPlanTierTests.test_the_planner_costs_a_kept_bundle_in_wave_boundaries` is the exact
shape for …

#### Reading at guide time
```bash
python3 -c "import sys;sys.path.insert(0,'.');t=open('impl-guide/SKILL.md',encoding='utf-8').read();b=t[t.index('Compose in this order'):t.index('### Step 5')];print('ownership ordered before tier:', b.index('file ownership') < b.index('Reasoning tier'), '/ tier boundary conditioned on the launch call:', any(k in b for k in ('per-agent','session-wide','launch call')))"
```

Measured 2026-08-19 on `96ec015`: `ownership ordered before tier: False / tier boundary
conditioned on the launch call: False`

#### Risks measured during planning

- `ExecutionPlanTierTests.test_the_planner_composes_execution_waves_by_tier_then_by_ownership`
  pins two literals out of the planner — "Tier plus start profile is a **guide-execution-wave
  assignment key**" and "one combination per guide execution wave, cheapest first" — and its own
  name asserts the tier-first order. The change necessarily reddens it (green today: 29 tests
  across …
- The same class's `test_the_shipped_plan_template_resolves_one_tier_per_agent` reads the shipped
  execution-plan template through `execution_plan_assignments` and asserts the wave→(tier,
  profile) map is `{1: economy/default, 2: standard/default, 3: high/default, 4: high/default}`
  plus one tier per agent line. An ownership-first template that re-numbers waves must keep that …
- Byte budget measured today: `impl-guide/SKILL.md` is 29,882 B (118 B to the 30,000 B payload
  target) and its invocation is 95,916 B against review-cycle's 95,966 B, so a net addition over
  +50 B flips `measured_max_skill` and reddens
  `ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure` plus the hardcoded
  `'review-cycle'` equality in …
- The finding's measured cost figures (IMPL-04 starting 42.2 min after wave 1 with nothing
  blocking it) come from committed guides that are immutable; the card must not rewrite
  `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
  to demonstrate the new rule.

---

### IMPL-08: `start-impl/SKILL

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-11`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** high
**Complexity:** M
**Files:** `start-impl/SKILL.md`, `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`

#### Context

`start-impl/SKILL.md`'s "Each agent gets:" list (SKILL.md, the bullet block immediately under that
phrase) carries exactly 12 items today and not one of them is a host execution fact; no
`*/SKILL.md` or `references/*.md` file contains 'not a hang', 'expected wall clock', 'explicit
timeout' or 'tool-level timeout'. The card adds a 13th item — how to resolve the required
toolchain on PATH, each mandated gate's measured wall clock, and the instruction to launch
anything above the harness's default command bound with an explicit larger bound because a
bound-kill is not a gate failure — and puts the general form in `references/runtime-execution.md`
Step 3: a launched agent inherits none of the orchestrator's environment knowledge, so the brief
carries it or the agent re-derives it. The hard part is not the wording: `start-impl/SKILL.md`
measures 29,995 B against a 30,000 B payload target, i.e. 5 B of headroom, so the 13th item is a
trim-for-trim edit in a heavily pinned file.

#### Definition of done

- The bullet block under `Each agent gets:` in `start-impl/SKILL.md` has 13 items, the new one
  naming (a) how the agent resolves the required toolchain on PATH, (b) each mandated gate's
  measured wall clock, and (c) that anything above the harness's default command bound is launched
  with an explicit larger bound because a bound-kill is not a gate failure.
- `references/runtime-execution.md`'s `## Step 3 — choose the workspace mode` section states the
  general form once: a launched agent inherits none of the orchestrator's environment knowledge,
  so the brief carries the host's execution facts or the agent re-derives them. The `## Step 3 —
  choose the workspace mode` heading text is unchanged.
- A contract test in `tests/test_runtime_execution_contract.py::RuntimeExecutionContractTests`
  asserts both halves — the statement in the adapter section and the citing/acting item in
  `start-impl/SKILL.md` — deriving the subject from the section body rather than from a line
  number.
- `python3 tools/skill_payload_budget.py` exits 0: `start-impl/SKILL.md` is at or under 30,000 B.
  It is 29,995 B today, so the card must trim at least the new item's byte cost from unpinned
  prose in the same file, or add a reviewed `TARGET_EXEMPTIONS` entry whose leading `NN,NNN B`
  figure equals the live measurement exactly.
- `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` is green: impl-guide's
  mandatory path (95,916 B) stays at or under the 96,000 B delivery ceiling — 84 B of headroom on
  `references/runtime-execution.md`, shared with OP-16, which edits the same file.
- `python3 -m unittest tests.test_runtime_execution_contract tests.test_report_content_contract`
  is green — in particular `test_the_copied_executor_block_scopes_every_testing_instruction` and
  `mandated_probe_columns()`, both of which read `start-impl/SKILL.md` and would catch a trim that
  removed pinned material.

#### Pattern to copy

Two shapes, both already in the tree. Prose: the first item of the same `Each agent gets:` list —
"`references/untrusted-content.md` — a launched agent inherits none of your context, and it is the
process that reads the tree" — is the exact 'the brief carries what the agent cannot inherit' form
the new item should mirror. Structure: `test_the_effort_rule_has_exactly_one_home` plus
`test_planner_and_executor_cite_the_adapter_for_a_kept_bundle` in
`tests/test_runtime_execution_contract.py` — one normative statement …

#### Reading at guide time
```bash
python3 -c "import pathlib,itertools; ls=pathlib.Path('start-impl/SKILL.md').read_text().splitlines(); i=next(n for n,l in enumerate(ls) if 'Each agent gets:' in l); s=pathlib.Path('references/runtime-execution.md').read_text().split('## Step 3',1)[1].split(chr(10)+'## ',1)[0]; print(len(list(itertools.takewhile(lambda l: l.lstrip().startswith('- '), ls[i+1:]))), sorted(p for p in ('PATH','wall clock','timeout','environment') if p in s))"
```

Measured 2026-08-19 on `96ec015`: `12 []`

#### Risks measured during planning

- `start-impl/SKILL.md` is 29,995 B — 5 B under the 30,000 B payload target measured now with
  `python3 tools/skill_payload_budget.py`. A 13th item of the shape the existing items use costs
  roughly 100-150 B, so the card MUST trim. Its family headroom (3,488 B) is irrelevant; the
  payload target is what fails.
- Trimming inside `start-impl/SKILL.md` is dangerous:
  `test_the_copied_executor_block_scopes_every_testing_instruction` closes the copied executor
  block's testing instructions BY INVERSION (an unapproved instruction fails, and a lost one fails
  too, asserted as a set equality), `mandated_probe_columns()`/`probe_identifier_pattern()` in
  tests/test_report_content_contract.py derive …
- `references/runtime-execution.md` has only 84 B of live headroom via impl-guide (95,916 B
  against the 96,000 B delivery ceiling) and OP-16 edits the same file. If both cards land
  independently without a shared trim plan, `test_no_invocation_exceeds_its_family_ceiling` fails
  on impl-guide.
- A new sentence in `references/runtime-execution.md` that happens to use `max()`, `take the
  highest`, `inherited effort is a resolution decision` or `the effort half of every agent`
  reddens the two 'exactly one home' sweeps, which scan every active instruction file, not just
  the one the card touched.

---

### IMPL-09: Both delivery skills carry a byte-identical paragraph beginning `Stage this report (git add) …

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-15`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** standard
**Complexity:** S
**Files:** `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`

#### Context

Both delivery skills carry a byte-identical paragraph beginning `Stage this report (git add) and
run the full test suite once, with it staged` (start-impl/SKILL.md:481, impl-verify/SKILL.md:487)
and neither mentions a concurrent foreign writer, so the orchestrator hand-typed `Another session
may share this working tree…` into 12 dispatches. Both paragraphs need one addition: the tree may
be shared, so stage by explicit path and never `git add -A`, and staged or untracked artifacts the
agent did not create are reported, never committed. Confirmed live: `{'start-impl': False,
'impl-verify': False}` for all four alternates.

#### Definition of done

- Both `start-impl/SKILL.md` and `impl-verify/SKILL.md`, at their existing `Stage this report (git
  add)` paragraph, state that the working tree may be shared with another session, that staging is
  by explicit path and never `git add -A`, and that staged or untracked artifacts the agent did
  not create are reported and never committed.
- The paragraph remains byte-identical between the two files — it is today (verified by
  paragraph-split comparison) — so neither skill carries a divergent half of the rule.
- The four existing assertions survive unchanged: `Stage this report (git add) and run the full
  test suite once, with it staged — the staged state is the measurement state` and `On a red
  staged run, unstage the report and re-run the suite to separate a defect in the report from a
  defect in the tree`, in each of `test_start_impl_stages_its_own_report_before_re_running_gates`
  and `test_impl_verify_stages_its_own_report_before_re_running_gates`.
- Each of those two tests gains one further separately-probed assertion for the shared-tree
  sentence, following the convention stated in their own comments (two sentences probed
  separately, because one probe covering both cannot show that either half alone is guarded).
- `python3 tools/skill_payload_budget.py` exits 0: `start-impl/SKILL.md` stays at or below 30,000
  B (it is 29,995 B — 5 B of headroom) and `impl-verify/SKILL.md` likewise (29,928 B — 72 B), so
  the addition is paid by an offsetting trim inside each file, not by a TARGET_EXEMPTIONS entry.
- `tests/fixtures/skill-behaviour/context-budget.json` is unchanged in the diff: start-impl 92,512
  B and impl-verify 95,175 B both sit below review-cycle's 95,966 B delivery maximum, so no family
  maximum moves as long as impl-verify grows by less than 791 B.
- A non-inert revert probe records the reddened set difference for each new assertion; the
  integrator, not the author, executes it.
- `PATH=/usr/local/opt/node@22/bin:$PATH python3 -m unittest tests.test_runtime_execution_contract
  tests.test_skill_behaviour` is green.

#### Pattern to copy

`tests/test_runtime_execution_contract.py::RuntimeExecutionContractTests::test_start_impl_stages_its_own_report_before_re_running_gates`
(line 2092) and its sibling `…test_impl_verify_stages_its_own_report_before_re_running_gates`
(line 2115) — the paired, one-per-skill shape that reads exactly this staging paragraph,
normalizes with `\" \".join(text.split())`, and probes two sentences on separate assertions. For
the prose, copy `session-wrap-up/SKILL.md:267` (`git add CLAUDE.md docs/ .claude/settings.json`),
the …

#### Reading at guide time
```bash
python3 -c "import pathlib;print({s: any(p in pathlib.Path(s+'/SKILL.md').read_text(encoding='utf-8') for p in ('another session','Another session','concurrent session','not yours')) for s in ('start-impl','impl-verify')})"
```

Measured 2026-08-19 on `96ec015`: `{'start-impl': False, 'impl-verify': False}`

#### Risks measured during planning

- MEASURED BUDGET: `start-impl/SKILL.md` is 29,995 B against the 30,000 B target and
  `tools/skill_payload_budget.py` returns exit 1 on over-target — 5 bytes of headroom for a
  roughly 200 B sentence. impl-verify has 72 B. Both additions therefore require a trim, and ten
  test modules read start-impl/SKILL.md, so a trim gated by only the runtime module can ship
  breakage in another …
- THE CHEAPER-LOOKING ALTERNATIVE IS WORSE. Putting the rule in `references/review-lifecycle.md`'s
  commit rule instead (line 280, `stage only the new lifecycle artifacts`) avoids the payload
  budget but lands on review-cycle's mandatory path — the delivery family maximum at 95,966 B
  against a 96,000 B ceiling, 34 B of headroom, measured — forcing the fixture and the delivery …
- The two paragraphs are byte-identical today and each is asserted separately; editing only one
  file leaves the other test green and the rule half-landed. This is the shape
  `test_impl_verify_stages_its_own_report_before_re_running_gates` exists for, and its comment
  says the rule was `reused verbatim rather than reformulated`.
- The prohibition is not hypothetical here: ``CR-31` of `docs/audits/code-review-report-v12.md``
  records `.review-lineage/v4/.append.lock` actually being committed by exactly this route, so the
  card should not weaken `never git add -A` into advice.

---

### IMPL-10: The `## Isolated workspace` section of `references/runtime-execution

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-16`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** standard
**Complexity:** S
**Files:** `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`

#### Context

The `## Isolated workspace` section of `references/runtime-execution.md` is 1,978 B covering
checkout, the commit-rule blockquote, recovery order and merge, and says nothing about what a
fresh worktree does NOT contain: slicing it between `## Isolated workspace` and `## Shared working
directory` and testing for node_modules / gitignored / untracked / install / dependenc / 'tracked
files' returns an empty list. The card adds one sentence after "Each agent gets its own checkout,
so agents may share file scope.": the worktree materializes tracked files only — gitignored build
inputs (node_modules, virtualenvs, caches) do not come with it — so the launch brief names the
project's own install command, an install failure is a reported blocker, and copying or symlinking
those directories from the source checkout is forbidden. The report's own headroom claim (84 B via
impl-guide) is confirmed live, so this is a trim-for-trim edit.

#### Definition of done

- `references/runtime-execution.md`'s `## Isolated workspace` section states that the worktree
  materializes tracked files only, that gitignored build inputs (node_modules, virtualenvs,
  caches) do not come with it, that the launch brief therefore names the project's own install
  command, that an install failure is a reported blocker, and that copying or symlinking those
  directories from the source checkout is forbidden.
- The card states explicitly whether the sentence goes inside the existing `Every agent prompt
  must carry the commit rule:` blockquote (which is copied verbatim into agent prompts) or outside
  it as adapter prose, and the placement matches what the DoD claims agents are told.
- A contract test in `tests/test_runtime_execution_contract.py::RuntimeExecutionContractTests`
  asserts the clause against the `## Isolated workspace` section body on whitespace-collapsed
  text, deriving the section by its heading rather than by line range.
- `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests` is
  green, including `test_the_adapter_covers_every_execution_path` — the `## Isolated workspace`
  heading is unchanged.
- `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` is green: impl-guide's
  mandatory path stays at or under 96,000 B. It is 95,916 B today — 84 B of live headroom on this
  file, shared with OP-11, so a combined trim plan is stated if both land.
- `python3 tools/skill_payload_budget.py` exits 0 (unchanged — no SKILL.md is edited by this
  card).

#### Pattern to copy

`test_the_adapter_owns_the_kept_bundle_resolution` in `tests/test_runtime_execution_contract.py`
(~line 2654): collapse `RUNTIME_REFERENCE` whitespace with `" ".join(text.split())` and `assertIn`
the normative clause, so a Markdown soft wrap cannot break the assertion. The prose shape to copy
is the section's own neighbour `**Never fake isolation.**` paragraph in Step 3 — a bolded lead,
the concrete consequence, and the forbidden shortcut named explicitly.

#### Reading at guide time
```bash
python3 -c "import pathlib; s=pathlib.Path('references/runtime-execution.md').read_text().split('## Isolated workspace',1)[1].split('## Shared working directory',1)[0]; print(sorted(p for p in ('node_modules','gitignored','untracked','install','dependenc','tracked files') if p in s))"
```

Measured 2026-08-19 on `96ec015`: `[]`

#### Risks measured during planning

- Only 84 B of live headroom on `references/runtime-execution.md`, measured as impl-guide's
  mandatory path at 95,916 B against the 96,000 B delivery ceiling. OP-11 edits the same file for
  the same 84 B; two independently landed cards breach
  `test_no_invocation_exceeds_its_family_ceiling`. The other consumers are looser (impl-verify 825
  B, start-impl 3,488 B) and review-cycle …
- `RUNTIME_REFERENCE_SECTIONS` pins `## Isolated workspace` and `## Shared working directory` as
  literal headings, and the observable slices between them — renaming either reddens
  `test_the_adapter_covers_every_execution_path` and silently breaks the observable.
- The section's blockquote is copied verbatim into every agent prompt. Putting the sentence inside
  it changes what agents are told; putting it outside changes only what the orchestrator reads.
  The finding's cost (632 s of npm ci, 4 agents hitting `Cannot find module`) is an agent-side
  cost, so an outside-the-blockquote placement may not achieve the effect the finding measures.
- `references/runtime-execution.md` is not on review-cycle's mandatory path, so editing it does
  NOT trigger the `context-budget.json` / `DELIVERY_REMEASUREMENT_HISTORY` byte-exact re-record
  cascade — but trimming it to pay for the addition still moves impl-guide, impl-verify and
  start-impl, all of which must stay under 96,000 B.

---

### IMPL-11: The `### Workstream report format` fenced block in `start-impl/SKILL

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-17`
**Wave:** W1 — start-impl and the launch/HEAD contract
**Reasoning tier:** standard
**Complexity:** S
**Files:** `start-impl/SKILL.md`, `tests/test_runtime_execution_contract.py`

#### Context

The `### Workstream report format` fenced block in `start-impl/SKILL.md` still defines exactly six
fields — `Workstream {letter}`, `Base`, `Commit`, `Summary`, `Deviations`, `Blocked` — with
nothing recording which gates the agent actually ran. The honesty half of the targeted-tests split
("say which checks you ran and which you left to integration") lives only in the numbered item 6
under `### Step 4: Implement`, which scopes the run but never forbids claiming a gate that was not
run. The card adds the field and the prohibition. The change itself is two short edits; the cost
is that the file has 5 bytes of payload headroom and that item 6 is pinned byte-exactly by a
contract constant.

#### Definition of done

- The `### Workstream report format` fenced block carries one new field recording gates run by the
  agent versus gates left to integration; the observable's field list gains exactly one entry with
  the existing six unchanged and in order.
- The numbered item 6 under `### Step 4: Implement` ("Run tests scoped to your role") states that
  claiming a gate that was not run is a reporting defect.
- `AGENT_TEST_SCOPE_INSTRUCTION` in `tests/test_runtime_execution_contract.py` is updated to the
  new byte-exact text and `python3 -m unittest
  tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_copied_executor_block_scopes_every_testing_instruction`
  is green (it asserts `set(derived) == APPROVED_AGENT_TESTING_INSTRUCTIONS`, an exact set
  equality).
- `test_the_executor_and_verifier_agree_the_verifier_measures_the_whole_tree` stays green — the
  verifier's whole-tree claim is still carried verbatim in start-impl and the sentence preceding
  it still names `/impl-verify`.
- A derived assertion fails when the report block loses the new field; the field set is derived
  from the block, never written as a literal list, and a revert probe records the reddened set
  (integrator-run).
- `python3 tools/skill_payload_budget.py` exits 0 with no new `TARGET_EXEMPTIONS` entry —
  `start-impl/SKILL.md` stays <= 30,000 B (today 29,995 B, so the additions must be offset by an
  equal or larger trim in the same file).

#### Pattern to copy

For the guard, `tests/test_runtime_execution_contract.py`'s inversion shape: `instruction_units()`
/ `agent_testing_instructions()` derive the subject set from the live section and each member must
belong to an approved set — copy that derive-then-require-membership form for the report block
instead of asserting a literal field list. For the field itself, the block's existing `Deviations:
{list or none}` / `Blocked: {list or none}` line shape is the one to match. The prohibition
sentence belongs in the same …

#### Reading at guide time
```bash
python3 -c "import pathlib,re;t=pathlib.Path('start-impl/SKILL.md').read_text(encoding='utf-8');b=t[t.index('### Workstream report format'):t.index('### Single-workstream fallback')].split(chr(96)*3)[1];print('workstream report fields:',re.findall(r'^([A-Z][^:\n]*):',b,re.M))"
```

Measured 2026-08-19 on `96ec015`: `workstream report fields: ['Workstream {letter}', 'Base',
'Commit', 'Summary', 'Deviations', 'Blocked']`

#### Risks measured during planning

- MEASURED: `APPROVED_AGENT_TESTING_INSTRUCTIONS` holds `AGENT_TEST_SCOPE_INSTRUCTION` as a
  verbatim string and the test asserts `set(instructions) == APPROVED_AGENT_TESTING_INSTRUCTIONS`.
  Any edit to numbered item 6 changes the derived unit and reddens a test that is green today
  (verified: Ran 6 tests, OK across this and the HEAD-precondition tests). The constant must be …
- MEASURED payload gate: `start-impl/SKILL.md` is 29,995 B against the 30,000 B target — 5 B.
  `tools/skill_payload_budget.py` returns 1 for a non-exempt over-target skill. The `Gates: {run
  by me} / {left to integration}` line alone is 46 B, so a trim inside the same file is required
  unless a reviewed exemption is added (whose recorded figure `stale_exemptions` then re-checks …
- MEASURED collision with OP-07, which also edits start-impl/SKILL.md against the same 5 B. Card
  them so one trim covers both, or the second to land reddens the payload gate.
- MEASURED (favourable): the `### Workstream report format` block is a bare ``` fence, not a
  ```markdown one, so `MARKDOWN_BLOCK`/`collect_templates` never sees it — adding a field there
  creates no template-role defect. Verified against `tests/contract_support.py::MARKDOWN_BLOCK`.

---

### IMPL-12: Neither `impl-verify/SKILL

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-01`
**Wave:** W2 — impl-verify, review-cycle and the skill-behaviour contracts
**Reasoning tier:** high
**Complexity:** M
**Files:** `impl-verify/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_skill_behaviour.py`

#### Context

Neither `impl-verify/SKILL.md` nor `review-cycle/SKILL.md` has any clause for a sibling
verification of the same commit in the same working tree: both carry the identical, test-pinned
sentence "The regression sweep is never scoped by this mode: the full test suite, the full
quality-gate block, and the holistic regression audit run whole, every time…"
(impl-verify/SKILL.md:144-145, review-cycle/SKILL.md:129-130) with nothing after it about reuse,
and review-cycle's verification dispatch (the `In \`run\`, invoke` paragraph and Steps row 3) says
nothing about how many verifications may share a tree. The card appends one sentence to each
pinned paragraph — the whole-block sweep is one measurement of one commit, and a verification of
the same commit in the same tree cites the existing run by exact commit and log path instead of
re-running it — plus a serialize-or-own-worktree rule in review-cycle's dispatch, and pins both
with a third sibling method in the class that already pins the other two halves. The measurement
is byte-tight and trap-dense: three separate tests read these exact sentences.

#### Definition of done

- `impl-verify/SKILL.md` carries a new sentence appended AFTER the verbatim
  `ReMeasurementScopeGuardTests.REGRESSION_EXEMPTION_SENTENCE` and BEFORE the `## REPORT FORMAT`
  heading, stating that the whole-block sweep is one measurement of one commit, not one per
  verification, and that a verification of the same commit in the same working tree cites that run
  by its exact commit and log path instead of re-running it.
- `python3 -c "import pathlib;print(pathlib.Path('impl-verify/SKILL.md').read_text().count('run
  whole, every time'))"` prints `1` — the appended sentence must not repeat that phrase, or
  `verifier_whole_tree_claim()` raises ValueError.
- `review-cycle/SKILL.md` states in its verification dispatch (the `In \`run\`, invoke …`
  paragraph or the Steps table row 3 Notes cell) that two verifications are never launched into
  one working tree at the same time: serialize them, or give each its own detached worktree via
  `references/scratch_workspace.py`.
- `tests/test_skill_behaviour.py::ReMeasurementScopeGuardTests` gains a third method of the same
  shape as its two existing ones — one `subTest` per file over `("impl-verify", "review-cycle")`,
  asserting the new clause on `re.sub(r"\s+", " ", read(files[skill]))` — and `python3 -m unittest
  tests.test_skill_behaviour.ReMeasurementScopeGuardTests` runs 3 tests OK with the two
  pre-existing methods unedited.
- `python3 -m unittest
  tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_executor_and_verifier_agree_the_verifier_measures_the_whole_tree
  tests.test_skill_behaviour.ImplVerifyInvocationContractTests` is green.
- `python3 tools/skill_payload_budget.py` exits 0: `impl-verify/SKILL.md` stays at or under 30,000
  B (29,928 B today, 72 B of headroom) and `review-cycle/SKILL.md` at or under 30,000 B (29,947 B
  today, 53 B).
- `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` is green: either the edit is
  byte-neutral on review-cycle's mandatory path (95,966 B against the 96,000 B delivery ceiling —
  34 B of headroom, the binding number), or `tests/fixtures/skill-behaviour/context-budget.json`
  (`measured_max_bytes`, `latest_remeasurement`, `current_remeasure`,
  `latest_remeasurement_rationale`) and `DELIVERY_REMEASUREMENT_HISTORY["latest"]` in …

#### Pattern to copy

`ReMeasurementScopeGuardTests` in `tests/test_skill_behaviour.py` — two class-level sentence
constants, each asserted per file with `subTest` over `("impl-verify", "review-cycle")` against
whitespace-collapsed text, with the docstring stating why a revert probe deleting one sentence
from one file reddens exactly one subTest. The new clause gets a third constant and a third method
in that same class. For the review-cycle dispatch half,
`test_the_uplift_rule_has_exactly_one_home` in …

#### Reading at guide time
```bash
python3 -c "import glob,pathlib; pats=('another verification','second verification','sibling verification','concurrent verification','two verifications','one measurement of one commit','cite that run','per verification'); print(sorted(f for f in glob.glob('*/SKILL.md')+glob.glob('references/*.md') if any(p in pathlib.Path(f).read_text() for p in pats)))"
```

Measured 2026-08-19 on `96ec015`: `[]`

#### Risks measured during planning

- `verifier_whole_tree_claim()` (tests/test_runtime_execution_contract.py:190) demands EXACTLY ONE
  occurrence of `run whole, every time` in impl-verify/SKILL.md and raises ValueError otherwise —
  the test ERRORS, it does not fail. Measured: the helper returns 'the full test suite, the full
  quality-gate block, and the holistic regression audit run whole, every time' today, and …
- `ReMeasurementScopeGuardTests` pins BOTH `SCOPE_SENTENCE` and `REGRESSION_EXEMPTION_SENTENCE` as
  verbatim literals in impl-verify/SKILL.md AND review-cycle/SKILL.md. Editing either sentence
  reddens up to 4 subTests. Measured baseline green: `Ran 3 tests in 0.012s OK`.
- `test_selective_pass_never_scopes_the_global_checks` slices impl-verify/SKILL.md at `## REPORT
  FORMAT` and requires the sweep fragments inside that slice — the new sentence must land before
  that heading.
- Byte headroom measured now: impl-verify/SKILL.md 29,928 B (72 B to the 30,000 B payload target;
  family headroom is a looser 825 B, so the payload target binds). review-cycle/SKILL.md 29,947 B
  (53 B to the payload target) but review-cycle's whole mandatory path is 95,966 B against the
  96,000 B delivery ceiling — 34 B, and that is the binding number.

---

### IMPL-13: `references/untrusted-content

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-10`
**Wave:** W2 — impl-verify, review-cycle and the skill-behaviour contracts
**Reasoning tier:** high
**Complexity:** L
**Files:** `references/untrusted-content.md`, `impl-verify/SKILL.md`, `tests/test_skill_behaviour.py`, `tests/test_runtime_execution_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`

#### Context

`references/untrusted-content.md` states the instructions-vs-data boundary and never the
claims-vs-evidence one, and `impl-verify/SKILL.md` step 2c says only `Do the tests PASS (run if
possible)` — so the rule `an artifact's assertions are not evidence they are true today; where
your measurement disagrees with the report, your measurement is the finding` was hand-typed into
all nine /impl-verify dispatches. The boundary's `## The rule` must add that an artifact's
assertion is not evidence, and step 2c must say the implementation report is a claim set to
re-measure. Confirmed live: no `assertion` / `not evidence that` / `evidence that a claim` / `true
today` in the boundary, and no `measurement is the finding` / `run the readings yourself` / `claim
to re-measure` / `claim set` in impl-verify.

#### Definition of done

- `references/untrusted-content.md` `## The rule` states that an artifact's assertions are also
  not evidence that they are true today — a report states what was measured when it was written —
  in wording that makes the observable's alternates match.
- The edit does not touch the sentence `The operator's own configuration sits on the other side of
  that line — …`: `operator_side_prefixes()` derives its allowlist from it and
  `test_the_operator_side_allowlist_is_derived_from_the_boundary_itself` asserts it yields exactly
  `{'CLAUDE.md', 'references/'}`, and the phrase `project and global memory` must survive.
- `impl-verify/SKILL.md` `#### 2c. Tests` says the implementation report is a claim set to
  re-measure, and that where the verifier's measurement disagrees with the report the measurement
  is the finding.
- All five families' `measured_max_bytes` are re-recorded in
  `tests/fixtures/skill-behaviour/context-budget.json` (review/delivery/experience/design/memory),
  because `references/untrusted-content.md` is on the mandatory path of the maximum-carrying skill
  in every family and `test_the_recorded_family_maximum_matches_a_live_remeasure` is a byte-exact
  equality, not a floor.
- The `design` ceiling is raised per the fixture's own `headroom_rule` (ceiling = measured_max *
  1.10 rounded up to the next 1,000 B) with its rationale: design-prototype is 50,993 B against a
  51,000 B ceiling — 7 B of headroom — and it, not delivery's 34 B, is the binding family for this
  file.
- The `delivery` ceiling is raised and its structured history extended: a new entry in
  `DELIVERY_REMEASUREMENT_HISTORY` (tests/test_skill_behaviour.py) plus the matching
  `latest_remeasurement` object, with `current - previous == delta_bytes` and
  `sum(component_deltas.values()) == delta_bytes`.
- `delivery_remeasurement_rationale_defects()` returns `[]` for both `current_remeasure` and
  `delivery.latest_remeasurement_rationale` independently — each must itself carry every retained
  transition (`93,709 -> 94,758 B`, `94,758 -> 95,258 B`, `95,258 -> 95,966 B`, and the new one)
  and its component arithmetic.
- `python3 tools/skill_payload_budget.py` exits 0 — `impl-verify/SKILL.md` is 29,928 B against the
  30,000 B target, so a step-2c addition over 72 B is paid by an offsetting trim in the same file.
- Two new separately-probed assertions: one in `UntrustedContentWiringTests` for the boundary
  sentence, one in `RuntimeExecutionContractTests` beside
  `test_impl_verify_stages_its_own_report_before_re_running_gates` for step 2c; each proven by a
  non-inert revert probe.
- `PATH=/usr/local/opt/node@22/bin:$PATH python3 -m unittest tests.test_skill_behaviour
  tests.test_runtime_execution_contract` is green.

#### Pattern to copy

`tests/test_skill_behaviour.py`, the self-contained `# --- Property 7: untrusted-content boundary
wiring ---` block (line 2797 onward) and its class `UntrustedContentWiringTests` — constants,
derivation helpers and tests in one place, with the reference's own sentence re-read on every run
instead of restated in the test. For the impl-verify half, copy
`RuntimeExecutionContractTests::test_impl_verify_stages_its_own_report_before_re_running_gates`
(tests/test_runtime_execution_contract.py:2115): whitespace-normalize …

#### Reading at guide time
```bash
python3 -c "import pathlib;u=pathlib.Path('references/untrusted-content.md').read_text(encoding='utf-8').lower();v=pathlib.Path('impl-verify/SKILL.md').read_text(encoding='utf-8').lower();print('boundary: an artifact assertion is not evidence:', any(p in u for p in ('assertion','not evidence that','evidence that a claim','true today')), '; impl-verify: the report is a claim to re-measure:', any(p in v for p in ('measurement is the finding','run the readings yourself','claim to re-measure','claim set')))"
```

Measured 2026-08-19 on `96ec015`: `boundary: an artifact assertion is not evidence: False ;
impl-verify: the report is a claim to re-measure: False`

#### Risks measured during planning

- THE FINDING'S OWN CHANGE CELL UNDERSTATES THE BUDGET. It names `review-cycle`'s family at 34 B.
  I measured every family that reaches `references/untrusted-content.md` — all five, since every
  one of the 20 skills reads it mandatorily (design-prototype/SKILL.md:151 is unconditional):
  review 3,337 B, delivery 34 B, experience 11,922 B, design 7 B, memory 628 B. The binding family
  …
- STAYING UNDER THE CEILING IS NOT ENOUGH.
  `test_the_recorded_family_maximum_matches_a_live_remeasure` compares `invocation_bytes()`
  byte-exactly against the fixture, so ANY net-nonzero change to `references/untrusted-content.md`
  reddens it in all five families at once. Only a byte-exact net-zero trim avoids re-recording
  five numbers.
- `test_delivery_remeasurement_delta_matches_structured_component_arithmetic` carries its own
  mutation control: it deletes the transition `93,709 -> 94,758 B` from each rationale and asserts
  the deletion fails independently. A rationale rewrite that drops or merges an old transition
  fails there, not in the fixture.
- A PRESENCE CHECK FOR THE OBVIOUS PHRASE READS AS ALREADY SATISFIED. `'never evidence' in
  references/untrusted-content.md` is True today — line 48, about a sentence's own authority, not
  about an artifact's assertions. `'claim' in …` is also True (line 45, `Not claimed authority`).
  Any assertion the card adds must avoid both, or it ships green against text that does not carry
  …

---

### IMPL-14: CLAUDE

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-12`
**Wave:** W2 — impl-verify, review-cycle and the skill-behaviour contracts
**Reasoning tier:** standard
**Complexity:** S
**Files:** `CLAUDE.md`, `tests/test_skill_behaviour.py`

#### Context

CLAUDE.md's context-budget gotcha still names `review` as "the tightest of the four families the
file actually reaches" and hardcodes `['families']['review']` /
`invocation_bytes('extended-code-review')` in the command it prescribes. Live measurement over the
skills whose `invocation_files()` actually contain `references/review-lifecycle.md` returns `[(34,
'delivery'), (628, 'memory'), (3337, 'review'), (11922, 'experience')]` — the binding family is
`delivery` at 34 B, held by review-cycle at 95,966 B against a 96,000 B ceiling. The gotcha's own
closing sentence already demands derivation over a recorded rationale; the fix is to make the
prescribed command take the file as its input instead of naming a winner. Note the scope boundary:
the second half of the recommendation must NOT be implemented by editing
`docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md`, which is
committed at `0b746e5` and immutable — only the guide later built from it can re-measure.

#### Definition of done

- CLAUDE.md's context-budget gotcha names no family as the binding one; the observable's `families
  the gotcha names as binding:` list is empty.
- The gotcha carries a command parameterised by the file being grown — it derives the family set
  from `invocation_files()` membership and the tightest headroom from `invocation_bytes()`,
  hardcoding neither a family key nor a skill name.
- Running that command for `references/review-lifecycle.md` prints the same binding pair the
  observable prints (today `(34, 'delivery')`), so the prose and the live tree agree.
- A new assertion in `tests/test_skill_behaviour.py::ContextCostTests` reddens both when the
  gotcha names a family literally and when the derivation it prescribes disagrees with a live
  remeasure; a revert probe records the reddened set (integrator-run).
- `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md` is
  byte-identical to its committed state at `0b746e5` (`git diff --stat 0b746e5 -- <that path>`
  empty) and `python3 references/finding_guard.py check --root . --base HEAD` exits 0.
- `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` is green.

#### Pattern to copy

`tests/test_binding_behaviour_claim_contract.py` — this repository's existing answer to "a
CLAUDE.md claim nobody re-derives": `claimed_dispositions()` parses the claims out of CLAUDE.md by
heading, `differential_disposition()` measures each one live, and
`test_claude_md_dispositions_match_the_live_differential_measurement` compares the two, with
`test_a_wrong_disposition_planted_in_turn_is_caught` proving the guard is not vacuous. Copy that
parse-claim / measure-live / compare triple. The new assertion belongs …

#### Reading at guide time
```bash
timeout 900 python3 -c "import pathlib,sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files,invocation_bytes,load_fixture;bud=load_fixture('context-budget.json')['families'];fam=load_fixture('families.json')['families'];g=[x for x in pathlib.Path('CLAUDE.md').read_text(encoding='utf-8').split(chr(10)+'- ') if 'context budget' in x][0];reach=lambda s:any('review-lifecycle.md' in str(p) for p in invocation_files(s));print('families the gotcha names as binding:',sorted(f for f in fam if chr(96)+f+chr(96) in g),'live tightest for review-lifecycle.md:',sorted((bud[f]['ceiling_bytes']-max(invocation_bytes(s) for s in sp['skills'] if reach(s)),f) for f,sp in fam.items() if any(reach(s) for s in sp['skills']))[0])"
```

Measured 2026-08-19 on `96ec015`: `families the gotcha names as binding: ['design', 'review'] live
tightest for review-lifecycle.md: (34, 'delivery')`

#### Risks measured during planning

- MEASURED scope trap:
  `docs/audits/operator-findings-20260819-1120-observable-rules-live-in-prompts.md` is committed
  at `0b746e5`. Its boundary paragraph carries the same wrong 3,337 B figure, but rewriting it is
  forbidden — `finding_guard check` compares committed artifacts against the base and is green
  today (642 findings, 425 cards, 126 open; 622 of 622 artifacts compared). …
- MEASURED: CLAUDE.md is on no skill's invocation path (`invocation_files()` for every family
  skill excludes it), so this card has zero context-budget and zero payload cost — which is itself
  part of the finding's point and removes the usual byte pressure.
- MEASURED: no test reads this gotcha today. Grepping `tests/` for CLAUDE.md shows it is opened
  only by the checkout-disposition guard, the goal-loop reserved-path list, and the brain-memory
  setup tests. A prose-only card therefore leaves the same error free to return — the guard is the
  load-bearing half.
- MEASURED substring trap in any guard written for this: `'review' in gotcha_text` is true from
  `review-lifecycle.md` and `review-cycle` alone. Match the backticked form (`` `review` ``) or
  the guard is vacuous — the observable above uses `chr(96)+f+chr(96)` for exactly this reason.

---

### IMPL-15: Neither `start-impl/SKILL

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-14`
**Wave:** W2 — impl-verify, review-cycle and the skill-behaviour contracts
**Reasoning tier:** standard
**Complexity:** M
**Files:** `start-impl/SKILL.md`, `review-cycle/SKILL.md`, `references/review-lifecycle.md`, `tests/test_skill_behaviour.py`

#### Context

Neither `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `review-cycle/SKILL.md` nor
`references/review-lifecycle.md` contains the string `npm run test`, and none of them mentions
`design-prototype` at all — so the Node gate block is re-run every round with no delivery skill
naming it or its subject set. The subject-set premise still reproduces at HEAD: exactly one path
resolution in the whole Node test tree reaches outside `design-prototype/`
(`design-prototype/tools/test/review-pages/template-contract.test.js:47`, resolving
`<repo>/references` and then filtering to the `design-prototype-*.md` names the skill cites),
`quality/check-node-coverage.js:21` sets `INVENTORY_ROOT` to `design-prototype/`, and `git diff
--name-only e17eb71 HEAD -- design-prototype/ 'references/design-prototype-*.md'` is still empty
across 15 commits. The card names the subject set once and states the carry-forward condition,
keeping "whole, every time" for the Python block.

#### Definition of done

- The Node block's subject set is named once, in one home: `design-prototype/**` plus the
  `references/design-prototype-*.md` files `design-prototype/SKILL.md` cites, with the evidence
  that exactly one path resolution under `design-prototype/tools/` reaches outside that tree.
- `start-impl/SKILL.md` and `review-cycle/SKILL.md` each state that when `git diff --name-only
  <verified-base> HEAD -- design-prototype/ 'references/design-prototype-*.md'` is empty, the
  previous run's Node verdict is carried forward by that exact command cited in the report, rather
  than re-measured.
- "whole, every time" is unchanged for the Python block, whose subject genuinely includes the
  round's own artifacts; `ReMeasurementScopeGuardTests.REGRESSION_EXEMPTION_SENTENCE` and
  `AGENT_TEST_SCOPE_INSTRUCTION` remain byte-identical, so the new rule is an adjacent sentence
  and never an edit of either.
- `impl-verify/SKILL.md` still contains exactly one occurrence of `run whole, every time`
  (`verifier_whole_tree_claim` raises `ValueError` on any other count).
- Both budgets hold at write time: `python3 tools/skill_payload_budget.py` exits 0 (measured today
  start-impl 29,995 B, review-cycle 29,947 B against the 30,000 B target), and the delivery
  context family is either unmoved — by putting the rule behind a conditional citation
  `mandatory_references()` excludes — or `tests/fixtures/skill-behaviour/context-budget.json` and
  `DELIVERY_REMEASUREMENT_HISTORY['latest']` are re-recorded in the same commit.
- A new test asserts, per file under its own `subTest`, that both delivery skills carry the
  carry-forward condition and the named subject set; proved by a revert probe recording the
  reddened set for each file separately.
- The documented Python gate block runs green with the round's own report staged; the Node block
  is run once for this round because the round itself touches `references/review-lifecycle.md`,
  which `design-prototype`-side contract tests read.

#### Pattern to copy

Two shapes, both already paid for here. (1) The already-carded sibling ``OP-01` of
`docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md`` is the identical move
on the Python side — name the derived subject set instead of mandating the whole suite — so this
card copies its framing rather than inventing a second one. (2) For where the bytes land: the
conditional-citation shape recorded in `tools/skill_payload_budget.py`'s `vault-review` exemption
(a conditional `references/runtime-execution.md` …

#### Reading at guide time
```bash
python3 -c "print({p: (('design-prototype' in open(p,encoding='utf-8').read()), any(k in open(p,encoding='utf-8').read() for k in ('npm run test','carried forward','carry forward'))) for p in ('start-impl/SKILL.md','review-cycle/SKILL.md')})"
```

Measured 2026-08-19 on `96ec015`: `{'start-impl/SKILL.md': (False, False),
'review-cycle/SKILL.md': (False, False)}`

#### Risks measured during planning

- `review-cycle/SKILL.md` **is** the recorded delivery maximum (95,966 B, `measured_max_skill:
  review-cycle`), so ANY byte change to it reddens
  `ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure` unless
  `context-budget.json` and `DELIVERY_REMEASUREMENT_HISTORY['latest']` are updated together; >34 B
  also breaches the 96,000 B ceiling. The fixture's own …
- `AGENT_TEST_SCOPE_INSTRUCTION` in `tests/test_runtime_execution_contract.py:114-121` is a
  verbatim copy of `start-impl/SKILL.md` step 6 and is asserted by **set equality** against the
  instruction units derived from the copied executor block — editing that sentence reddens it, and
  the same test also requires the extracted `impl-verify` claim to appear verbatim in
  `start-impl`. …
- `ReMeasurementScopeGuardTests.REGRESSION_EXEMPTION_SENTENCE` pins the review-cycle/impl-verify
  sentence verbatim for both files under separate subTests; it is deliberately written so that
  deleting one sentence from one file reddens exactly one subTest. All of these are green today
  (29 tests across the three classes I ran).
- Scope collision: ``OP-01` of
  `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md`` is already carded
  and edits the same two delivery skills at their staging/gate sentences. Two cards writing
  `start-impl/SKILL.md` and `review-cycle/SKILL.md` in one wave violates the disjoint-ownership
  rule; they belong to the same workstream or different waves.

---

### IMPL-16: The `landed` bullet in `references/review-lifecycle

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-06`
**Wave:** W3 — the lifecycle contract and impl-guide
**Reasoning tier:** standard
**Complexity:** S
**Files:** `references/review-lifecycle.md`, `tests/test_report_content_contract.py`

#### Context

The `landed` bullet in `references/review-lifecycle.md` (`## Finding decisions`, the bullet
beginning "`landed` closes a finding no card planned…") defines the three tail cells `Delivery
commit`, `Read how` and `Value at decision` but never says WHO produces them or in WHICH pass. The
only place that says it is `impl-guide/SKILL.md` step 6 — "only after you run that finding's own
observable yourself, now, and record the commit, the command and what it printed" — a file a
dispatched triage agent never opens. The card appends one sentence to the end of the `landed`
bullet: the three tail cells are produced by whoever judges the finding `landed`, in the pass that
judges it, including the `git log -S` that resolves the delivery commit — because that pass has
already opened the row and run the reading. This is documentation-contract work only;
`references/review-lifecycle.md` itself states the checker "never reads what a filled cell says",
so no `finding_guard.py` change is admissible evidence.

#### Definition of done

- The `landed` bullet under `## Finding decisions` in `references/review-lifecycle.md` ends with a
  sentence naming the producer of the three tail cells (the pass that judges the finding `landed`)
  and naming `git log -S` as the delivery-commit resolution.
- The rule reads as one statement plus at most one acting citation: `impl-guide/SKILL.md` step 6
  either keeps its acting instruction or cites the lifecycle bullet, and no third
  active-instruction file states it — verified with the same
  `active_instruction_markdown(records)` sweep `test_the_uplift_rule_has_exactly_one_home` uses.
- A contract test derives the new clause OUT OF `references/review-lifecycle.md` by regex search
  and raises (never defaults to an empty subject) when it no longer resolves, in the shape of
  `revert_probe_terms()` / `LIFECYCLE_PROBE_TERM` / `LIFECYCLE_REDDENED_TERM` in
  `tests/test_report_content_contract.py`.
- `python3 -m unittest tests.test_report_content_contract
  tests.test_skill_behaviour.ContextCostTests` is green.
- `python3 -m unittest tests.test_finding_guard` is green — the guard is untouched; no new
  decision-cell reading is added.
- Bytes: the edit is net-zero on `references/review-lifecycle.md` (18,972 B today), or
  `tests/fixtures/skill-behaviour/context-budget.json` and
  `DELIVERY_REMEASUREMENT_HISTORY["latest"]` are both re-recorded. Live binding headroom is 34 B
  (review-cycle's mandatory path at 95,966 B against the 96,000 B delivery ceiling), NOT the 3,337
  B the review family shows.

#### Pattern to copy

`revert_probe_terms()` with `LIFECYCLE_PROBE_TERM = re.compile(r"the admissible form is the
([a-z]+ probe):")` and `LIFECYCLE_REDDENED_TERM` in `tests/test_report_content_contract.py`
(~lines 2849-2950): the rule's vocabulary is searched out of `references/review-lifecycle.md` on
whitespace-joined text (soft wraps split clauses) and a non-match raises an AssertionError saying
to move the derivation with the contract rather than typing the words into the test. The prose
shape to copy is the neighbouring …

#### Reading at guide time
```bash
python3 -c "import glob,pathlib; pats=('own observable yourself','in the pass that judges','git log -S'); print(sorted(f for f in glob.glob('*/SKILL.md')+glob.glob('references/*.md') if any(p in pathlib.Path(f).read_text() for p in pats)))"
```

Measured 2026-08-19 on `96ec015`: `['impl-guide/SKILL.md']`

#### Risks measured during planning

- The binding byte constraint is 34 B, not the review family's 3,337 B:
  `references/review-lifecycle.md` sits on the mandatory path of extended-code-review
  (66,663/70,000), conversion-review (118,078/130,000), vault-review (65,372/66,000 — 628 B),
  impl-guide (95,916/96,000 — 84 B) and review-cycle (95,966/96,000 — 34 B). Measured with
  `invocation_bytes()` at HEAD.
- Any non-zero net byte change to `references/review-lifecycle.md` moves review-cycle's total and
  therefore requires `context-budget.json`'s `measured_max_bytes` + `latest_remeasurement` + both
  rationale strings AND `DELIVERY_REMEASUREMENT_HISTORY["latest"]` in
  `tests/test_skill_behaviour.py` to be updated together;
  `test_the_recorded_family_maximum_matches_a_live_remeasure` …
- No existing single-home sweep keys on this rule's wording — the two that exist match
  `max()`/`take the highest` and `inherited effort is a resolution decision`/`the effort half of
  every agent` — so stating the rule in review-lifecycle.md alongside impl-guide step 6 reddens
  nothing today. That also means the invariant is unguarded unless the card writes the guard.
- Removing impl-guide/SKILL.md step 6's sentence outright to keep one home would drop the acting
  instruction from the only skill that actually writes decision rows; the finding asks for the
  rule to live beside the row contract, not for the planner to lose it.

---

### IMPL-17: The `landed` bullet in `references/review-lifecycle

**Source:** `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-13`
**Wave:** W3 — the lifecycle contract and impl-guide
**Reasoning tier:** standard
**Complexity:** M
**Files:** `references/review-lifecycle.md`, `tests/test_report_content_contract.py`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`

#### Context

The `landed` bullet in `references/review-lifecycle.md`'s second `## Finding decisions` section
states the three mandatory tail cells (`Delivery commit`, `Read how`, `Value at decision`) and
that "The checker resolves the commit and never runs the command: a report is data" — but says
nothing about how the commit is obtained or proved. Measured on the bullet's own text: no `git log
-S`, no `content search`, no `NOT-FOUND`, no `rev-parse --verify`. Sweeping every `*/SKILL.md` and
`references/*.md` for `rev-parse --verify`, `never type a SHA` or `40-hex` returns `[]` — the
strings live only inside `references/finding_guard.py`. I confirmed the load-bearing claim
empirically at HEAD: `git rev-parse --verify 78657e3f8ac5a3c1e0e26f2b03e3f7f4ba6b02f7` exits 0 and
echoes the fabricated SHA, while the `^{commit}` peel exits 128 with `fatal: Not a valid object
name`.

#### Definition of done

- The `landed` bullet in `references/review-lifecycle.md` states how the `Delivery commit` is
  obtained and proved: found by content search on a symbol the fix introduced or removed (`git log
  -S`), proved differentially by running the `Read how` at `<commit>^` and at `<commit>` and
  showing two different values — a commit whose parent already behaves like the fix is the wrong
  commit — and `NOT-FOUND` reported rather than a plausible wrong SHA.
- The same bullet carries the sentence that generalizes to every SHA this toolkit writes into an
  artifact: read it from git, never type it, because `git rev-parse --verify` exits 0 and echoes
  any well-formed 40-hex string, so a fabricated SHA is shape-valid. If the resolving form is
  named, it is the peeled one (`^{commit}` / `git cat-file -e <sha>^{commit}`), which is what
  `_resolve_base` and `analyze` in `references/finding_guard.py` already use.
- A guard reads the bullet by searching for its defining clause and raises rather than returning
  an empty subject set when the clause has moved.
- The four-family context-budget re-record is done exactly as for `#OP-03` — `review`, `delivery`,
  `experience`, `memory` — plus the delivery history record and both rationale strings when the
  delivery ceiling moves.
- `python3 -m unittest tests.test_report_content_contract tests.test_skill_behaviour
  tests.test_finding_guard` is green.
- `python3 references/finding_guard.py check --root . --base HEAD` exits 0.

#### Pattern to copy

`revert_probe_terms()` in tests/test_report_content_contract.py (with `LIFECYCLE_CONTRACT`,
`LIFECYCLE_PROBE_TERM`, `LIFECYCLE_REDDENED_TERM`) — it whitespace-joins
`references/review-lifecycle.md`, searches for the defining clause with a compiled regex, and
raises `AssertionError` when the clause no longer resolves rather than returning a default,
precisely so a moved contract cannot empty the subject set. For the prose shape, copy the
`discharged` bullet directly above `landed`: it states its evidence cell, what …

#### Reading at guide time
```bash
python3 -c "import pathlib;t=' '.join(pathlib.Path('references/review-lifecycle.md').read_text(encoding='utf-8').split());a=t.index(chr(96)+'landed'+chr(96)+' closes a finding');b=t[a:t.index('A committed decision is never edited',a)];print('landed bullet says how the delivery commit is found:', any(k in b for k in ('git log -S','content search','NOT-FOUND')), '- and that a typed 40-hex SHA is shape-valid:', 'rev-parse --verify' in b)"
```

Measured 2026-08-19 on `96ec015`: `landed bullet says how the delivery commit is found: False -
and that a typed 40-hex SHA is shape-valid: False`

#### Risks measured during planning

- MEASURED — same file as `#OP-03`, so the same one-byte cost: any edit reddens
  `test_the_recorded_family_maximum_matches_a_live_remeasure` for all four families plus
  `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`, and the binding
  headroom is `delivery`'s 34 B (review-cycle 95,966 / 96,000), not `review`'s 3,337 B. Card these
  two together or the …
- MEASURED — the source report's own expected-effect command sweeps every `*/SKILL.md` and
  `references/*.md` for `rev-parse --verify`. `#OP-02` of the SAME report (critical) adds exactly
  that string to `references/runtime-execution.md`, so OP-02 landing alone flips OP-13's recorded
  observable from `[]` to non-empty while OP-13's own work is untouched — a false pass. Use the …
- The added prose must not contradict the guard: `references/finding_guard.py` resolves the
  delivery commit with the peeled `rev-parse --verify --quiet --end-of-options <commit>^{commit}`
  form, which does NOT accept a fabricated SHA. Writing "`git rev-parse --verify` echoes any
  40-hex string" without saying it is the BARE form would misdescribe the checker.
- The bullet sits in the SECOND `## Finding decisions` heading (there are two occurrences at lines
  87 and 95 of the file); a naive first-match anchor lands in the wrong block.

---

### IMPL-18: Neither `session-learnings/` nor `docs/learnings/` exists at HEAD; the routing corpus holds 20 …

**Source:** `docs/audits/operator-findings-20260819-1440-session-learnings-skills.md#OP-01`
**Wave:** W4 — the two new skills
**Reasoning tier:** high
**Complexity:** L
**Files:** `session-learnings/SKILL.md`, `session-learnings/references`, `CLAUDE.md`, `AGENTS.md`, `README.md`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`

#### Context

Neither `session-learnings/` nor `docs/learnings/` exists at HEAD; the routing corpus holds 20
skills. The seven numbered constraints under `## Requirements the cards must carry` in the source
report are authoritative — read them, do not re-derive them. What needed grounding is what a new
skill costs here, and I measured it end to end in an isolated `git archive HEAD` copy: a bare
`session-learnings/` directory with a `SKILL.md`, a `references -> ../references` symlink and a
frontmatter description reddens 33 subtests across 10 distinct tests; after the wiring below, the
same three modules run 210 tests green. `install.sh` needs no edit — both its symlink sweep and
its broken-references check glob `*/SKILL.md`, so a new skill only needs the inner symlink and a
rerun. Two structural facts also confirmed: `docs/learnings/` is outside `finding_guard.py`'s scan
roots (`docs/audits`, `docs/impl-guides`) and outside `active_instruction_markdown()`'s subject
set (excluded by the `docs/` prefix), so constraint 3 — a learning that mints no identity — is
already true by construction rather than needing enforcement.

#### Definition of done

- `session-learnings/SKILL.md` exists with frontmatter `name:` and `description:`, and
  `session-learnings/references` is a symlink whose `readlink()` is exactly `../references`
  (`test_every_skill_has_frontmatter_and_shared_reference_link`).
- It cites `references/untrusted-content.md` on an UNCONDITIONAL path — a conditional citation is
  separately detected — because the skill names paths it did not author (the transcript, workflow
  journals, gate logs).
  `UntrustedContentWiringTests.test_no_installed_skill_currently_escapes_the_obligation` is the
  check.
- It cites `references/version-display.md` exactly once and names its display target on that
  citation (both `test_every_skill_cites_the_version_display_rule_exactly_once` and
  `test_every_version_display_citation_names_a_display_target`; copy `kickstart/SKILL.md:19`).
- `session-learnings` is named inside the skill-inventory REGION of each of the three docs — `##
  Skill map` in CLAUDE.md, `## Skills` in AGENTS.md, `## Skills` in README.md. A mention elsewhere
  in the file is not credited (`test_a_name_only_outside_the_inventory_region_is_not_credited`).
- `tests/fixtures/skill-behaviour/families.json` declares it — either in a family or in
  `unassigned` with its reason. `unassigned` is the pattern that fits (kickstart and learn-project
  are there because they emit no lifecycle artifact; a learning is not one either) and it also
  avoids owing a routing brief, which a family member does.
- `tests/fixtures/skill-behaviour/routing-briefs.json` is re-measured: the `measured` block
  (`false_claims`, `strongest_competitor_ratio`, counts) matches the live corpus, every new
  secondary match carries a named non-empty `allowances` entry rather than a threshold change, and
  each `known_limit` brief's recorded
  `measured_winner`/`measured_winner_score`/`measured_expected_score`/`measured_expected_ratio` is
  re-derived.
- The seven numbered constraints of the source report are each traceable to text in the skill:
  skills-repo resolution by explicit argument then config file (copy `brain-memory/SKILL.md`'s `##
  Resolve the local vault first`), one minute-stamped report per invocation under
  `docs/learnings/`, no `## Findings` / `## Handoff` / finding IDs, the five lenses and the
  verification-is-not-duplication rule with a per-repetition verdict, never reading a …
- `python3 -m unittest tests.test_skill_behaviour tests.test_version_consistency
  tests.test_lightweight_contract` is green, `python3 tools/skill_payload_budget.py; echo EXIT=$?`
  prints `EXIT=0` with `session-learnings` under 30,000 B and unexempt, and `./install.sh` reports
  the new link.

#### Pattern to copy

For the skill's own shape, `open-threads/SKILL.md` — the smallest lifecycle-adjacent skill at
3,921 B, carrying the unconditional untrusted-content read (line 23) and the one-line
version-display citation with its display target (line 15). For constraint 1's path resolution,
`brain-memory/SKILL.md`'s `## Resolve the local vault first` section: resolve from a config file,
read it before touching any path, never infer it from a username, an old session or an example,
and say plainly when it is missing rather than …

#### Reading at guide time
```bash
python3 -c "import json,pathlib;d=json.loads(pathlib.Path('tests/fixtures/skill-behaviour/families.json').read_text());print('session-learnings SKILL.md:', pathlib.Path('session-learnings/SKILL.md').exists(), '- declared in families.json:', 'session-learnings' in set(d['unassigned']) or any('session-learnings' in f['skills'] for f in d['families'].values()), '- routing corpus size:', len(sorted(pathlib.Path('.').glob('*/SKILL.md'))))"
```

Measured 2026-08-19 on `96ec015`: `session-learnings SKILL.md: False - declared in families.json:
False - routing corpus size: 20`

#### Risks measured during planning

- MEASURED, and this is the ratio-to-winner trap the repository already recorded — reproduced live
  for this exact addition. A candidate `session-learnings` description took
  `strongest_competitor_ratio` from 0.461 to 0.509 and `false_claims` from 0 to 2. One of the two
  is `session-learnings` itself claiming the memory brief 'Save what we decided in this session'
  at 0.509 …
- MEASURED — adding any skill also makes three `known_limit` briefs' recorded ratios stale: 0.098
  to 0.093, 0.174 to 0.172, and 0.57 to 0.603. `test_known_limit_briefs_stay_accurately_measured`
  compares them exactly, so the fixture must be re-derived, not hand-adjusted. Applying the full
  recipe (2 allowances + re-derived known_limits + re-recorded `measured`) took the probe to 0 …
- MEASURED — the exact reddened set for a bare new skill directory, before any wiring:
  `test_every_discovered_skill_is_named_in_each_documents_inventory_region` (3 subtests),
  `RoutingTests.test_every_family_and_every_installed_skill_is_accounted_for`,
  `test_recorded_routing_measurement_equals_the_live_corpus`,
  `test_no_skill_outside_the_expected_set_claims_any_brief`, …
- MEASURED — the untrusted-content obligation is content-derived, not a list: a placeholder body
  naming no path outside `CLAUDE.md`/`references/` fails
  `test_no_installed_skill_currently_escapes_the_obligation` even WITH the citation present.
  Naming the transcript, `subagents/workflows/` and `docs/learnings/` made it pass. The citation
  must also be unconditional — …

---

### IMPL-19: Neither `ingest-learnings/` nor `docs/learnings/` exists at HEAD; `skill_files()` does not …

**Source:** `docs/audits/operator-findings-20260819-1440-session-learnings-skills.md#OP-02`
**Wave:** W4 — the two new skills
**Reasoning tier:** high
**Complexity:** L
**Files:** `ingest-learnings/SKILL.md`, `ingest-learnings/references`, `docs/learnings/`, `README.md`, `AGENTS.md`, `CLAUDE.md`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`

#### Context

Neither `ingest-learnings/` nor `docs/learnings/` exists at HEAD; `skill_files()` does not
discover the skill and `findings_emitters()` does not list it. The source report's `##
Requirements the cards must carry` section already enumerates six numbered constraints for this
skill (runs in the skills repository over `docs/learnings/`; state derived from Markdown with no
registry/sidecar; three states `ingested`/`rejected`/`open` with a decision table in the same
shape `## Finding decisions` uses; refuses to mint a duplicate of an already-open subject; emits
an ordinary operator-findings report with stable IDs, expected effects and a five-field `##
Handoff`; idempotent over an unchanged corpus) — the card carries them, it does not re-derive
them. What needed grounding is the cost of adding a 21st skill to this repository, which is
entirely in derived sweeps and hand-recorded fixtures, and one of them is a measured trap.

#### Definition of done

- `ingest-learnings/SKILL.md` exists with `ingest-learnings/references -> ../references` as a real
  symlink, and `./install.sh` links it without triggering the broken-references refusal.
- `docs/learnings/` exists as the corpus root, and the skill states that it is outside the
  lifecycle graph — `finding_guard` reaches only `docs/audits/` and `docs/impl-guides/`
  (`references/finding_guard.py:1363`, `:1968`), so a learning mints no identity.
- State is derived from Markdown only: the decision table lives in the ingest report, names the
  learning file and the entry, and carries exactly the three states `ingested` (with the finding
  ref), `rejected` (with reason and revisit condition), `open`. No registry, event log, JSON
  sidecar or generated manifest is added anywhere in the tree.
- Before minting, the skill checks the open set with `python3 references/finding_guard.py open`
  and refuses a finding duplicating an already-open subject, naming `review-cycle`'s terminator §5
  as the reason.
- The emitted report is an ordinary source report at
  `docs/audits/operator-findings-YYYYMMDD-HHMM-{short-scope}.md` with `## Findings`, one `##
  Expected effects` row per emitted finding, and the five-field `## Handoff` — so
  `expected_effect_defects()` and the evidence-skill sweeps pass with no per-skill exception.
- Re-running over an unchanged corpus produces no new report and no new finding, and the skill
  says so in a checkable form.
- `ingest-learnings` is named in `README.md`'s `## Skills`, `AGENTS.md`'s `## Skills` and
  `CLAUDE.md`'s `## Skill map` —
  `tests/test_version_consistency.py::test_every_discovered_skill_is_named_in_each_documents_inventory_region`
  green.
- `tests/fixtures/skill-behaviour/families.json` declares it in a family (with `evidence_skills`
  membership, since it mints findings) or in `unassigned` with a non-empty reason; if a new family
  is created, `context-budget.json` gains a matching ceiling entry and `routing-briefs.json` gains
  a Polish brief for it.
- `tests/fixtures/skill-behaviour/routing-briefs.json` carries at least one brief the skill wins
  (or a `routing_gaps` reason), its `measured` block is re-recorded, and every competitor crossing
  the 0.5 ratio gets a named per-brief `allowances` entry with a reason — never a
  `claim_threshold` change.
- `ingest-learnings/SKILL.md` cites `references/version-display.md` exactly once naming its own
  display target, and cites `references/untrusted-content.md` on the **mandatory** path (it opens
  learnings it did not author, and `untrusted_content_defects()` refuses a conditional citation).
- `python3 tools/skill_payload_budget.py` exits 0 with the new skill listed `ok` (≤ 30,000 B, no
  `TARGET_EXEMPTIONS` entry).
- The stale skill counts are updated in the same commit: `CLAUDE.md:5` ("20-skill"),
  `CLAUDE.md:327` ("20 discovered skills"), `CLAUDE.md:525` ("all 20 skills"), `AGENTS.md:3`
  ("20-skill").

#### Pattern to copy

`outcome-review/` is the closest existing skill by shape and the one to copy end to end: it is a
delivery-family `evidence_skills` member that takes explicit report paths, emits an ordinary
findings report with stable IDs and a five-field `## Handoff`, closes and reopens nothing, and
carries `outcome-review/references -> ../references`. For the emitted report's own path form,
reuse the existing `docs/audits/operator-findings-YYYYMMDD-HHMM-{short-scope}.md` template
placeholder — it is already a …

#### Reading at guide time
```bash
python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import skill_files, skill_texts, findings_emitters;import pathlib;print('discovered:', 'ingest-learnings' in skill_files(), '/ emits findings:', 'ingest-learnings' in findings_emitters(skill_texts()), '/ corpus dir:', pathlib.Path('docs/learnings').is_dir())"
```

Measured 2026-08-19 on `96ec015`: `discovered: False / emits findings: False / corpus dir: False`

#### Risks measured during planning

- **Measured, not imagined — the ratio-compression trap fires here.** Simulating the corpus with
  both new descriptions added produced two false claims at the 0.5 threshold, including
  `brain-memory` at 0.509 on the `We marked this finding as verified…` brief whose expected owner
  is `outcome-review`. brain-memory's own score barely moved (1.7101 → 1.6398); the *winner's*
  score …
- `test_recorded_routing_measurement_equals_the_live_corpus` compares
  `measured.strongest_competitor_ratio` for byte-exact equality after rounding to 3 places. Adding
  `ingest-learnings` **alone** moves it 0.461 → 0.457 with zero false claims, so the fixture is
  stale even in the clean case; `briefs`, `single_owner_briefs`, `polish_briefs`,
  `language_counts` and …
- `test_every_declared_skill_is_the_expected_winner_of_some_brief` means a family member that owns
  no brief fails unless it carries a `routing_gaps` entry;
  `test_every_family_and_every_installed_skill_is_accounted_for` asserts `declared ==
  set(skill_files())`, so an undeclared new skill fails immediately; and
  `test_every_family_has_a_recorded_ceiling` asserts `set(context-budget …
- Cheap because measured: `install.sh` derives its sweep from `for skill in "$REPO_DIR"/*/` and
  `tests/test_install_contract.py` builds a throwaway repository, so **no** install code or test
  changes — only the real `references -> ../references` symlink. Likewise `docs/learnings/` is
  excluded from `active_instruction_markdown()` (which drops the `docs/` prefix), so learnings …

---
## Execution plan

Four waves, **strictly sequential**, one agent each. Wave N+1 bases on wave N's committed head.

| Wave | Cards | Tier | Owns |
|---|---|---|---|
| W1 — start-impl and the launch/HEAD contract | IMPL-01, IMPL-02, IMPL-03, IMPL-04, IMPL-05, IMPL-06, IMPL-07, IMPL-08, IMPL-09, IMPL-10, IMPL-11 | high | `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `start-impl/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json` … |
| W2 — impl-verify, review-cycle and the skill-behaviour contracts | IMPL-12, IMPL-13, IMPL-14, IMPL-15 | high | `CLAUDE.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`, `references/untrusted-content.md`, `review-cycle/SKILL.md`, `start-impl/SKILL.md` … |
| W3 — the lifecycle contract and impl-guide | IMPL-16, IMPL-17 | standard | `references/review-lifecycle.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_report_content_contract.py`, `tests/test_skill_behaviour.py` |
| W4 — the two new skills | IMPL-18, IMPL-19 | high | `AGENTS.md`, `CLAUDE.md`, `README.md`, `docs/learnings/`, `ingest-learnings/SKILL.md`, `ingest-learnings/references` … |

W1 carries eleven cards and is the largest; it is also the most homogeneous — every one of them is
about how an agent is launched and what it is told. W4 creates two new skill directories and is the
only wave that adds files rather than editing them; it may run first or last, but not concurrently,
because it writes `tests/test_lightweight_contract.py` and the routing fixtures that W1–W3's byte and
behaviour assertions read.

Integration runs both documented gate blocks whole with Node 22 first on `PATH`, then the single byte
cascade, then re-measures. The staged re-run of this round's report uses the **derived** subject set —
the modules reading `tracked_markdown_records()` — not the whole suite.

## Gates this guide raises

| # | Gate | Question for the operator |
|---|---|---|
| 1 | scope | Two cards create new skills. A new skill changes the skill map in three files that must stay byte-identical, `install.sh`, the routing fixtures, the context-budget families and the payload budget. Confirm the toolkit is to grow from 20 to 22 skills. |
| 2 | decision | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01` still needs its `rejected` row, carried over from the previous guide's gate table and not yet answered. |

## Handoff
- Source: `docs/audits/operator-findings-20260819-1230-session-waste.md`, `docs/audits/operator-findings-20260819-1440-session-learnings-skills.md`
- Scope: `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-02`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-03`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-04`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-05`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-07`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-08`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-09`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-11`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-15`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-16`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-17`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-01`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-10`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-12`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-14`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-06`, `docs/audits/operator-findings-20260819-1230-session-waste.md#OP-13`, `docs/audits/operator-findings-20260819-1440-session-learnings-skills.md#OP-01`, `docs/audits/operator-findings-20260819-1440-session-learnings-skills.md#OP-02`
- State: `planned`
- Evidence: `96ec015`; all 19 refs re-confirmed `still_live: true`; the card-file graph measured as one connected component under four different reductions, which is why the round is sequential; the three pinned-sentence traps measured by the grounding pass
- Next: `/start-impl docs/impl-guides/session-learnings-impl-guide-20260819-1620.md`
