*plumbrule v12.0.1*

# Operator findings — the delegated launch routes every tier to one pinned pair against the contract's own table, one thread per wave, and a commit path that leaves its own commit without evidence

**Generated:** 2026-09-05 19:22:40 CEST
**Toolkit version:** 12.0.1
**Source:** operator instruction on 2026-09-05 during round 4 of `docs/impl-guides/review-cycle-delivery-20260904-2130.md` — "popraw delegowanie do codexa bo na pewno się da wybrać model i effort i dać mu agentów", with "napraw ten routing do codexa", "I co codex dzieli sobie na agenty o różnych modelach?" and, on `F-19`, "czy naprawisz żeby ten blocked nie powtarzał się" — queued as `D-08` by `add-to-cycle` (index empty, phase `implement`) and admitted at the round-4 boundary (index empty, phase `success`, `22ea98b`). Specification: `docs/specs/delegation-routing-and-admission-coverage-20260905-1922.md`.
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

Four delegated waves of round 4, and both delegated rounds before it, launched `gpt-6-astra` at
`xhigh` for every card whose tier was `high`. The contract they ran under already said something
else: `references/runtime-execution.md` `## Advisory calibration` routes `high` to Sol at its
strongest accepted effort, `standard` to Luna then Terra, `economy` to Luna, and the account's
`model/list`, read live over the control socket, returns seven models with efforts to `ultra`. The
pin came from a probe of guessed model names on 2026-09-04 (`F-10`), was written into the contract by
round 3 as a dated section, and nothing reddened, because `tier_honouring` compares a declaration with
the launch it was written from. Round 4's first verification was then refused before admission for a
reason of the same family: the tool that committed the implementation report left that commit without
the writer evidence the contract demands (`F-19`). Each finding below is one mechanism of those two
outcomes, measured over tracked files or the live daemon, never inferred from a report.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | "napraw ten routing do codexa … jakoś dobrze się routują typy modeli" / "na pewno się da wybrać model i effort" — a card's model and effort are chosen, not pinned once | E-01, E-02, E-03, E-04, E-05, E-06 | OP-01 |
| B-02 | "…i dać mu agentów" — two readings kept, both checkable: N agents of one wave launched concurrently; Codex in-session sub-agents with their own pairs | E-01, E-07, E-08, E-09, E-10, E-14 | OP-02, OP-03 |
| B-03 | "czy naprawisz żeby ten blocked nie powtarzał się" — the `F-19` pre-admission refusal must not recur | E-11, E-12, E-13 | OP-04, OP-05 |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | this conversation, 2026-09-05 (the four quotations in **Source**) | the request as worded; "dać mu agentów" carries two readings, both retained | observed | B-01, B-02, B-03 |
| E-02 | runtime | `model/list` over `~/.codex/app-server-control/app-server-control.sock`, read at every wave-3+ launch (`scratchpad/round4/wave*/models.json`) | seven models: `gpt-6-astra`, `gpt-5.6-sol`, `gpt-5.6-terra` (efforts to `ultra`), `gpt-5.6-luna` (to `max`), `gpt-5.5`, `gpt-5.4-mini`, `gpt-5.3-codex-spark` (to `xhigh`); one page, `nextCursor` null | observed | OP-01 |
| E-03 | local | `references/runtime-execution.md` `## Advisory calibration` and `### Delegated Codex CLI calibration (measured 2026-09-05)` at `22ea98b` | the table routes `high` → Sol at its strongest accepted effort, `standard` → Luna → Terra, `economy` → Luna; the dated section, rewritten by round 4's `IMPL-6`, states the seven-model catalogue and defers to that table | observed | OP-01 |
| E-04 | local | the OP-01 reading below, run at `22ea98b` | no `def resolve_…` for a tier in `tools/tier_honouring.py` or `tools/launch_preconditions.py`; `TIER_WORDS` exist; `codex_preflight` validates whatever pair it is handed | observed | OP-01 |
| E-05 | local | `.claude/settings.json` `permissions.allow`, read by the OP-01 reading | four delegated grants, every one pinning `--model gpt-6-astra` | observed | OP-01 |
| E-06 | history | `docs/cycle-state/review-cycle-delivery-20260904-2130-failures-20260904-2130.md` `F-10`; `…-decisions…md` `D-09`; `python3 tools/tier_honouring.py report` over waves 1–5 | every wave `agree` — a hand-resolved declaration agrees with the launch it was written from; waves 4–5 ran Sol/`ultra` under `D-07` with no grant | observed | OP-01 |
| E-07 | local | `tools/round_evidence.py` `collect` argparse (`--capture … action="append"`), read by the OP-02 reading | N captures per collection are accepted today | observed | OP-02 |
| E-08 | local | `start-impl/SKILL.md`, `references/runtime-execution.md`, read by the OP-02 reading at `22ea98b` | no sentence launches several delegated agents of one wave concurrently | observed | OP-02 |
| E-09 | runtime | the daemon's own refusal text, 2026-09-05 (`thread/list` with `sourceKinds: ["bogus"]`) | the source-kind enum: `cli`, `vscode`, `exec`, `appServer`, `subAgent`, `subAgentReview`, `subAgentCompact`, `subAgentThreadSpawn`, `subAgentOther`, `unknown` | observed | OP-03 |
| E-10 | local | `references/runtime-execution.md:458` and `tools/protected_runtime_record.py`, read by the OP-03 reading | `multi_agent_v1__spawn_agent` is documented for the orchestrator; the codex adapter has no `subAgent`, `spawn_agent` or `parentThreadId` reading | observed | OP-03 |
| E-11 | local | `tools/lifecycle_gate_dispatch.py` `_commit_gated_plan`, read by the OP-04 reading | the commit path neither takes nor requires an integration capture | observed | OP-04 |
| E-12 | history | `docs/impl-guides/operator-findings-20260905-1225-convergence-provenance-impl-guide-20260905-1330-verify-report-20260905-1748.md`; `…-failures…md` `F-19` | `round evidence blocked: admitted tree changed paths differ from terminal writer union`; exactly one path outside the union, the implementation report's own commit `3c2d60d` | observed | OP-04, OP-05 |
| E-13 | local | `impl-verify/SKILL.md`, `start-impl/SKILL.md`, read by the OP-05 reading at `22ea98b` | neither skill requires `admitted-state` to pass against HEAD before a verifier is launched | observed | OP-05 |
| E-14 | operator | this conversation: "I co codex dzieli sobie na agenty o różnych modelach? Dobrze działa ta delegacja?" | the in-session sub-agent reading of B-02 is the operator's own, not a model prior | observed | B-02, OP-03 |
| E-15 | runtime | `thread/read` of the smoke thread `01a07197-…`, 2026-09-05 | the thread row carries `parentThreadId: null`, `forkedFromId: null` — the linkage field a child would carry exists in the schema | observed | A-02 |
| E-16 | model-prior | none | that Codex's `multi_agent` children are listed under the `subAgent*` source kinds with `parentThreadId` set to the root | hypothesis | A-02 |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | E-01 ("dać mu agentów") versus itself — two readings: N agents per wave, or in-session sub-agents | which finding is emitted for B-02 | both readings are the operator's (E-01 and E-14), each independently checkable, so both are emitted (OP-02, OP-03); nothing is chosen by preference | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | the advisory table's Sol, Luna and Terra are the catalogue's `gpt-5.6-sol`, `gpt-5.6-luna`, `gpt-5.6-terra` | E-03 names versus E-02 names | the three names appear exactly once each in E-02; the round-4 waves 4–5 preflight for `gpt-5.6-sol`/`ultra` returned `ready` | yes | confirmed |
| A-02 | a `multi_agent` child thread is listed under a `subAgent*` source kind and carries `parentThreadId` = the root | E-16, E-09, E-15 | start one child from a delegated root and read `thread/read` on it — not done in this session (no child has been started) | no — OP-03 names both repair routes and its reading does not depend on it | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| `G-TARGET` | **Target** above | this repository, the toolkit as its own target | cleared |
| `G-ACCEPTANCE` | every `OP-nn` below carries an executable `Read how` with its value at emission | each requested outcome is independently checkable | cleared |
| `G-REFERENCE` | E-02, E-03, E-06, E-12 present and current at `22ea98b` | no named material missing or stale | not-triggered |
| `G-INJECTION` | none of the read material addresses the agent | — | not-triggered |
| `G-CONFLICT` | C-01 | resolved by E-14: both readings are the operator's own | cleared |
| `G-EVIDENCE` | every `OP-nn` rests on observed rows (E-02…E-13); the one model prior (E-16) supports only the non-material A-02 | no finding rests on a prior | cleared |
| `G-WEB` | `Web: skip` — local files and the live daemon settle every material claim (E-02, E-03, E-04, E-07, E-09, E-11, E-13); the App Server model-discovery page `references/runtime-execution.md` cites is not needed for a reading the live socket answers | no current primary web source required | not-triggered |
| `G-DECISION` | C-01 | two readings, both emitted; no scope chosen by preference | cleared |

## Findings

| ID | Sev | Area | Finding |
|---|---|---|---|
| OP-01 | critical | `references/runtime-execution.md` `## Advisory calibration`; `tools/tier_honouring.py`, `tools/launch_preconditions.py`, `.claude/settings.json` | **Every tier resolved to one pinned pair against the contract's own routing table, on a false premise, and the tier check cannot see the table.** The dated section said the account "exposes `gpt-6-astra` alone" from round 3 until round 4's `IMPL-6` rewrote it; `model/list` returns seven (E-02). The prose is now true (E-03), and nothing executes it: no function in `tools/` resolves a tier to a pair (E-04), `codex_preflight` validates whatever pair it is handed, `declare` records the executed pair, `tier_honouring` compares that record to the launch and so agrees with any self-written declaration (E-06), and all four delegated grants pin `--model gpt-6-astra` (E-05) so the routed models have no grant. Repair shape: a code-owned resolver `(tier, profile, live catalogue) → (model, effort)` that reads the catalogue itself and is pinned to the advisory table by a reader; `declare` refusing a launch whose pair is not the resolved one unless a recorded degradation names why; one exact grant per routed model, never a wildcard. |
| OP-02 | high | a guide execution wave with N agents, against `start-impl/SKILL.md` and the launch tooling | **A wave is launched as one delegated thread, serially, though the evidence side already accepts N writers.** `collect` takes `--capture` repeatedly and the wave gate reads N receipts (E-07), but neither `start-impl/SKILL.md` nor the contract says how N agents of one wave are launched concurrently with N pairs, N worktrees and N launch contexts (E-08); round 4's launch script was one agent per wave by construction. Repair shape: a per-agent launch context (`calls`, `output`, `record` per agent), N detached worktrees cut at the same base, N daemon threads started before any is awaited, one `collect` over N+1 captures, and the skill text that says so. |
| OP-03 | medium | Codex `multi_agent` children (`spawn_agent`, `wait_agent`, `list_agents`, per-child `model`/`reasoning`) against the writer evidence contract | **A delegated root may spawn children with their own pairs, but the codex adapter reads only the root rollout, so bytes a child wrote carry provenance nothing can read.** `references/runtime-execution.md:458` documents `multi_agent_v1__spawn_agent` for the orchestrator; `tools/protected_runtime_record.py` has no `subAgent`, `spawn_agent` or `parentThreadId` reading (E-10), while the daemon lists children under their own source kinds (E-09). Repair shape, one of two: the delegated launch refuses `--enable multi_agent` and admission refuses a root whose children exist; or child rollouts (found by `parentThreadId` = root, A-02) are bound to the root's writer row and their pairs recorded beside it. |
| OP-04 | high | `tools/lifecycle_gate_dispatch.py --then-commit`, against the rule round 4's `IMPL-6` landed ("Report and stage-table commits need their own terminal evidence writers: no path class is exempt") | **The tool that commits a lifecycle artifact leaves that commit without the writer evidence the contract demands, so the next admission refuses by construction.** Round 4's first verification was refused at the writer union because the implementation report's own commit `3c2d60d` had no integration capture after it (E-12, `F-19`); the orchestrator repaired it by hand with one capture on base `W5` to HEAD, and every later commit of the round needed the same manual step. Repair shape: `--then-commit` takes the integration capture itself after the commit it made (base: the last writer `W` it is handed, or the previous admitted head), writes it beside the round's captures, and refuses to report success without it; a reader in `tests/test_lifecycle_gate_dispatch.py` asserts the capture exists and resolves to the commit. |
| OP-05 | medium | `impl-verify/SKILL.md` and `start-impl/SKILL.md`, against `## Protected independent admission` | **Nothing in the skills makes the orchestrator prove admission against HEAD before launching a verifier, so a refused verifier is the first reader of a state the orchestrator could have read for free.** Round 4's first attempt cost a fresh `claude-opus-5`/`xhigh` session (239 k tokens, 12 min) to discover what `python3 tools/round_evidence.py admitted-state …` reports in a second (E-12, E-13). Repair shape: one mandatory pre-launch step in both skills — `admitted-state` against the current HEAD with the round's collection must exit 0 before any verifier is launched — pinned by a reader that reddens either skill without the sentence. |

## Expected effects

Every reading below is exact over tracked files; the five readings use substring or bounded-window
regex matches and declare them as proxies with their negative controls, executed at emission.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-01` | whether any tool resolves a tier to a pair, whether the advisory table routes `high` to Sol, and how many distinct models the delegated grants pin | `python3 -c "import json,pathlib,re;r=pathlib.Path('references/runtime-execution.md').read_text();t=pathlib.Path('tools/tier_honouring.py').read_text()+pathlib.Path('tools/launch_preconditions.py').read_text();a=json.loads(pathlib.Path('.claude/settings.json').read_text())['permissions']['allow'];g=[x for x in a if 'codex' in x and '--model' in x];print({'tools_resolve_a_tier_to_a_pair':any(('def resolve_'+n) in t for n in ('codex_pair','pair','tier')),'advisory_table_routes_high_to_sol':bool(re.search(r'.high. .[^\n]*Sol',r)),'distinct_models_pinned_by_grants':sorted({re.search(r'--model (\S+)',x).group(1) for x in g}),'control_grants_exist':len(a)>0})"` — proxy: the resolver substrings and the table-row regex; negative control: `references/version-display.md` in place of the contract → `advisory_table_routes_high_to_sol: False` | `{'tools_resolve_a_tier_to_a_pair': False, 'advisory_table_routes_high_to_sol': True, 'distinct_models_pinned_by_grants': ['gpt-6-astra'], 'control_grants_exist': True}` |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-02` | whether any delivery text names launching several delegated agents of one wave concurrently, against the collector that already accepts many captures | `python3 -c "import pathlib,re;s=pathlib.Path('start-impl/SKILL.md').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();t=pathlib.Path('tools/round_evidence.py').read_text();print({'start_impl_names_one_thread_or_worktree_per_agent':any(re.search(r'one (delegated )?'+w+' per agent',s) for w in ('thread','launch','worktree','workspace')),'contract_names_parallel_delegated_agents':bool(re.search(r'parallel[^\n]{0,120}delegated',r) or re.search(r'delegated[^\n]{0,120}parallel',r)),'collect_accepts_many_captures':bool(re.search(r'--capture.{0,40}append',t)),'control_start_impl_read':len(s)>0})"` — proxy: regexes over a bounded window; negative control: `references/version-display.md` → `contract_names_parallel_delegated_agents: False` | `{'start_impl_names_one_thread_or_worktree_per_agent': False, 'contract_names_parallel_delegated_agents': False, 'collect_accepts_many_captures': True, 'control_start_impl_read': True}` |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-03` | whether the codex adapter reads child threads and whether the contract binds child evidence | `python3 -c "import pathlib,re;p=pathlib.Path('tools/protected_runtime_record.py').read_text();r=pathlib.Path('references/runtime-execution.md').read_text();print({'adapter_reads_child_threads':any(k in p for k in ('subAgent','spawn_agent','parentThreadId')),'contract_documents_spawn_agent':'spawn_agent' in r,'contract_binds_child_evidence':any(re.search(r'child[^\n]{0,100}'+w,r) for w in ('rollout','evidence','record')),'control_adapter_read':len(p)>0})"` — proxy: substrings and a bounded-window regex; negative control: `tools/codex_thread.py` → `adapter_reads_child_threads: False` | `{'adapter_reads_child_threads': False, 'contract_documents_spawn_agent': True, 'contract_binds_child_evidence': False, 'control_adapter_read': True}` |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-04` | whether the dispatcher's commit path takes or requires an integration capture | `python3 -c "import pathlib;t=pathlib.Path('tools/lifecycle_gate_dispatch.py').read_text();i=t.index('def _commit_gated_plan');body=t[i:i+3000];print({'then_commit_takes_a_capture':('round_evidence' in body) or ('capture' in body),'then_commit_exists':'--then-commit' in t,'control_dispatcher_read':len(t)>0})"` — proxy: substrings inside the commit function's body; negative control: `tools/codex` (the launcher) → `then_commit_takes_a_capture: False` | `{'then_commit_takes_a_capture': False, 'then_commit_exists': True, 'control_dispatcher_read': True}` |
| `docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md#OP-05` | whether either delivery skill requires `admitted-state` to pass against HEAD before a verifier is launched | `python3 -c "import pathlib,re;v=pathlib.Path('impl-verify/SKILL.md').read_text();s=pathlib.Path('start-impl/SKILL.md').read_text();f=lambda t:bool(re.search(r'admitted-state[^.]{0,200}(before|prior to)[^.]{0,80}(launch|verifier)',t,re.I) or re.search(r'(before|prior to)[^.]{0,80}(launch|verifier)[^.]{0,200}admitted-state',t,re.I));print({'impl_verify_requires_admission_before_launch':f(v),'start_impl_requires_admission_before_launch':f(s),'control_both_read':len(v)>0 and len(s)>0})"` — proxy: bounded-window regex; negative control: `references/version-display.md` → `False` | `{'impl_verify_requires_admission_before_launch': False, 'start_impl_requires_admission_before_launch': False, 'control_both_read': True}` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | a code-owned resolver from tier and profile plus the live catalogue to one pair, pinned to the advisory table by a reader; `declare` refuses an unresolved pair without a recorded degradation; one exact grant per routed model | the OP-01 reading returns a resolver, `distinct_models_pinned_by_grants` with more than one entry, and a live launch at `high` that resolves to Sol at the strongest accepted effort | E-02, E-03, E-04, E-05, E-06; A-01 | the advisory table's own text |
| OP-02 | per-agent launch contexts, N worktrees, N concurrent daemon threads, one `collect` over N+1 captures, the skill sentence that says so | the OP-02 reading's two prose keys turn `True`; a two-agent wave gates exit 0 with three receipts | E-07, E-08 | packing rules of `impl-guide` Step 4 |
| OP-03 | either refuse `--enable multi_agent` on delegated launches and refuse admission of a root with children, or bind child rollouts to the root's writer row | the OP-03 reading's `adapter_reads_child_threads` or a refusal test turns `True`; a root with one child either admits with the child's row or is refused by name | E-09, E-10; A-02 | the orchestrator's own `spawn_agent` use |
| OP-04 | `--then-commit` takes the integration capture for the commit it made and refuses success without it | the OP-04 reading's `then_commit_takes_a_capture` turns `True`; a committed report is followed by a capture that resolves to that commit | E-11, E-12 | the plain `git commit` the orchestrator uses for cycle-state files, which the contract treats the same way and the reader will cover next |
| OP-05 | one mandatory pre-launch step in both skills: `admitted-state` against HEAD exits 0 before any verifier launch, pinned by a reader | the OP-05 reading's two keys turn `True` | E-12, E-13 | the verifier's own admission derivation, unchanged |

## Handoff
- Source: `operator instruction, 2026-09-05, queued as D-08 and admitted through add-to-cycle at the round-4 boundary (22ea98b); specification docs/specs/delegation-routing-and-admission-coverage-20260905-1922.md`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`
- State: `reviewed`
- Evidence: `22ea98b168f8b74fb4b6890306afd262049612b7` — every `Read how` above run at emission from the repository root with the values recorded; `model/list` read live at the wave-3, wave-4 and wave-5 launches; `tier_honouring.py report` `agree` for all five round-4 waves; the round-4 first verification's refusal text in `…-verify-report-20260905-1748.md`
- **What must not be built:** not a second routing table — the advisory table in `references/runtime-execution.md` is the one deliberate model-name exception and stays the source; the resolver reads it, a reader pins the two to each other, and nothing duplicates it into `CLAUDE.md` or a JSON sidecar. Not a wildcard model grant. Not a relaxation of `tier_honouring` or of the writer-union rule: the fixes add the missing comparison and the missing capture; they remove no check.
- **What must not be lost:** `OP-01`'s premise is the operator's own correction and `F-10`'s measurement; the round-4 launches are the evidence, not the rule. `OP-03` is the boundary that keeps generated writer evidence worth generating — a child thread's bytes either have a row or the launch is refused. `OP-04`/`OP-05` exist because a rule the toolkit enforces must be one the toolkit also performs.
- Next: `/impl-guide docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md medium`
