# Latest Changes Review — v15.4.0: cheaper coordination, independent judgment owners

*plumbrule v15.4.0*

**Scope:** the ten Codex-authored commits that make up v15.4.0, `c80cca54^..80acfe96` (base `a6da29e5575adbe5139c72a0e74b81ca1c172ac2`, head `80acfe967441fc5e4634ba550cf03c1a9a29d5c5`), branch `codex/round12-toolkit-repairs`

**Diff size:** 24 files changed, +899/-201 lines (5 skill/reference prose files, 4 tools modules, 11 test modules, 1 fixture, CHANGELOG, CLAUDE.md, version.txt)

**Areas reviewed:** 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 15, 16, 17, 18, 19, 20, 22, 23

## Method

The route plan (`tools/review_route_plan.py`, consumer `latest`) routed all 24 changed paths: the four tools modules `sensitive`/`FULL`, prose to C1/C2/C5, tests to C1/C2/C4. Nine independent reviewers ran in parallel: four cluster sweeps (C1, C2, C3+C4, C5), four hotspot deep dives (preflight admission, terminal owner and `protected_codex`, the resolver and alias change, prose and test-diff integrity) and the ponytail complexity pass. Their 68 raw findings were deduplicated into 26 clusters, and each cluster went to an adversarial verifier that re-ran it in its own detached worktree and tried to refute it. 25 survived: 22 confirmed by execution, 3 plausible by prose trace (LCR-06, LCR-18, LCR-19). One was refuted: `terminal_owner.collect` accepting a historical Codex Sol owner is documented, tested intent, and `protected_codex.protected_pair` refuses Sol at launch for all four envelope routes. Every runnable `Read how` below was re-executed verbatim by the synthesis owner from the repository root and printed exactly the recorded value. The five revert probes were run by their verifiers; LCR-14 and LCR-25 were re-run by the synthesis owner.

**What the range gets right.** The floors match the stated intent: new Codex judgment launches resolve `gpt-6-astra/ultra` on every envelope route, Claude judgment launches resolve Opus 5.5 at `xhigh` (`max` for a high judged rung), implementation and mechanical routes are untouched, and retained historical owners stay collectable. The defects are in how the new check meets existing envelope shapes (LCR-01), its error channel (LCR-02), what it does not reach (LCR-03, LCR-04, LCR-06), authority silently moved by byte trims (LCR-05, LCR-10, LCR-20), and new branches no test kills.

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| LCR-01 | ❌ crit. | `tools/protected_runtime_record.py:912` | `_admit_judgment_pair` (new) feeds the package `start_profile` into the judgment floor and, for `promoted`, reads `advisory_claude_column()[tier][1]`. The Claude `high` row has a single rung, so the documented envelope `required_reasoning_tier=high` + `start_profile=promoted` (what a promoted package produces for a high judged card; committed verify reports carry it) yields an empty allow-list: `claude-opus-5-5/max`, `claude-fable-5/xhigh` and `/high` are all refused as "below the required floor high/promoted". Base `a6da29e5` returned `ready`. Every Claude impl-verify, outcome-review and closing-redo launch for such a package is blocked, with no admissible workaround. | Stop the implementation Start profile from selecting a rung the runtime column does not have: clamp per runtime (Claude high/promoted to high/default) in `resolve_judgment_route`, or fall back to the tier's only rung. Fix the unit test that pins claude-code high/promoted, and add a `preflight_launch` test where opus/max is ready and opus/xhigh is refused. |
| LCR-02 | ⚠️ med. | `tools/protected_runtime_record.py:882` | New refusals from `resolve_judgment_route`, `codex_preflight` and `advisory_claude_column` are plain `ValueError`/`TypeError`, while `_cli` catches only `OSError`, `ProtectedAdmissionError` and `InnerRedispatchError`. An inventory in the pre-15.4.0 documented shape (no `runtime`) now dies with a traceback, `JUDGMENT_ROUTE_UNRESOLVED: invalid protected route None 'standard'/'default'`, that never names the missing key. A below-floor pair exits 1 where `runtime-execution.md` documents "exits 0 for `ready` and `blocked` alike: read `status`". | Return the canonical `pre-admission-blocked-v1` handoff for judgment refusals, or at least wrap them in `ProtectedAdmissionError` naming the missing `runtime`/`catalogue` field. Align the documented exit contract and add a CLI test for the no-runtime inventory. |
| LCR-03 | ⚠️ med. | `tools/protected_runtime_record.py:2138` | The judgment floor exists only in the self-declared `--preflight` inventory (plus Codex `protected_pair` and the terminal owner). `produce_record` mints a canonical admission for a Claude verifier whose native record says `claude-sonnet-5/xhigh`. No code or round-record field checks planning, semantic-review, synthesis, gate or inline main-session owners: disposition 3 under review-lifecycle `## Action-rule enforcement`. CHANGELOG [15.4.0] and the new CLAUDE.md bullet still present weaker-coordinate rejection and owner routing as delivered. | Re-check the floor on the native accepted pair inside `produce_record` for new launches (historical reads untouched), or bind the preflight-admitted pair into the route. Record judgment-owner model/effort where a reader can check it, or reword CHANGELOG/CLAUDE.md to the routes actually enforced. |
| LCR-04 | ⚠️ med. | `latest-changes-review/SKILL.md:133` | Nine skills still declare "Resolve routes and capabilities only through ... `## Task-class routing policy`" without the new `## Independent judgment routing`, and six files state the review floor as "`standard/promoted` or stronger": Sol in Codex, below the new Astra judgment floor. A Codex session following its own skill text can review or synthesize inline at Sol. Only agents resolved through `launch_preconditions.py rung` get the floor. | Name both sections in every consumer declaration, or add one sentence pointing at `resolve_judgment_route`/`rung`. Replace "`standard/promoted` or stronger" with "the resolved judgment floor", and state that an inline main-session review must meet it or be delegated. |
| LCR-05 | ⚠️ med. | `start-impl/SKILL.md:188` | "identify competing card interpretations and put them to the operator at an operator gate" became "the planning owner identifies competing card interpretations; unresolved choices reach an operator gate". A model may now settle a scope ambiguity the operator used to decide. The CHANGELOG does not mention it, `references/worker-execution-protocol.md` still has the orchestrator raise ambiguity at an operator gate, and judgment-routing.md defines no relay for an owner's operator question. A byte-neutral mutation to "skip any operator gate" keeps every reader green. | Restore the obligation: the planning owner returns every competing interpretation and the coordinator raises each at the operator gate, or record an explicit operator decision for the narrower rule. Add a relay sentence to judgment-routing.md, and make `test_orchestrator_half_carries_the_operator_gate` reject a conditioned gate. |
| LCR-06 | ⚠️ med. | `review-cycle/SKILL.md:205` | For capability/direct-change entries the coordinator authors the source report through `operator-brief`: OP rows, severity and Expected effects. judgment-routing.md classes that as scope/DoD interpretation for a judgment owner, yet neither review-cycle's source-authoring paragraph, `operator-brief/SKILL.md` nor `references/review-cycle-change-entry.md` routes the step to `## Independent judgment routing`. The artifact that defines the whole cycle's scope is therefore written at the cheaper coordinator's rung (plausible; prose trace). | Declare operator-brief source authoring `planning`/`final`, or add an explicit judgment-owner dispatch sentence; leave the coordinator intake transport and operator gates. |
| LCR-07 | ⚠️ med. | `tools/protected_runtime_record.py:873` | Six new admission branches survive deletion: the call/context runtime mismatch, the envelope-pair mismatch, the malformed-envelope and malformed-`execution_context` guards, the CLI-catalogue `codex_preflight` call, and a fail-open `allowed.append(pair)` inserted in the CLI-catalogue branch. Each mutation leaves the 115 tests of the three modules that reach preflight green, and the `status: ready` CLI-catalogue path has no positive test. | Add one test per branch asserting the exact `ProtectedAdmissionError` and that `launch` was not called, plus CLI-catalogue cases where Astra is ready and Sol is refused. |
| LCR-08 | 💡 low | `tools/protected_runtime_record.py:881` | `RUNTIME_EXECUTION_CONTRACT.read_text()` has no `encoding=`, unlike `resolve_judgment_route`, `resolve_codex_pair` and `rung`. Under a non-UTF-8 locale (`LC_ALL=en_US.ISO8859-1`) the arrows of the advisory table decode as mojibake and the promoted arms disappear. Preflight then refuses `claude-opus-5-5/xhigh`, the exact pair `rung` emits, and every Codex Astra pair. | Use `read_text(encoding="utf-8")` or the existing `read_runtime_contract()`, here and at the moved read in `terminal_owner._resolved_pair`. |
| LCR-09 | 💡 low | `tools/protected_runtime_record.py:885` | The floor comes from `required_reasoning_tier`, and `reasoning_tier` is read only when the first is absent. The envelope `{reasoning_tier: high, required_reasoning_tier: standard}` admits `claude-opus-5-5/xhigh`, below the envelope's own declared rung, which the same pair without `required_reasoning_tier` is refused for. The pair still meets the required tier, so the gap is narrow. | Take the floor as the maximum of `resolve_judgment_route` over every present tier field, mirror it in `protected_codex.protected_pair`, and add a test. |
| LCR-10 | 💡 low | `start-impl/SKILL.md:192` | "Launch no agent whose success criteria you could not verify" became "Launch only with planning-owner approved criteria", dropping the verifiability condition. start-impl's runtime action declarations name no `planning` action and never say who "the planning owner" is (the guide's author or a fresh launch per wave), so a cheap session either approves criteria itself or launches unaccounted owners. | Keep "criteria you could verify" beside approval and define the planning owner (the committed guide's cards count as approved; launch an owner only for an unresolved interpretation); declare `planning`/`final` if a launch is required. |
| LCR-11 | 💡 low | `redo-code-review/SKILL.md:130` | "seeded-defect miss requires fresh stronger review" has no stronger rung on Codex any more: semantic review now starts at Astra, the top rung, and "a failure at the top/Astra rung stays failed". Before 15.4.0 a Sol review could escalate to Astra; now every Codex miss ends `BLOCKED`. Fail-closed, but undocumented. | State the top-rung case in the task-class row and in redo-code-review: a fresh independent same-rung owner counts as the retry, or the miss goes to an operator gate. |
| LCR-12 | 💡 low | `tools/terminal_owner.py:633` | `collect` replaced exact pair equality with `_launched_pair_allowed`, and no test feeds it an owner below the original floor: `return True` as that helper's first statement leaves `tests.test_terminal_owner` and `tests.test_terminal_effect_gate` green (62 tests). Launch always resolves today's floor, so only historical or tampered evidence reaches this check. | Add a collect-level test with a below-floor envelope/native pair asserting "native owner does not meet the protected reasoning floor", plus a unit test of `_launched_pair_allowed`. |
| LCR-13 | 💡 low | `tests/test_full_measurements_contract.py:500` | The test of the documented preflight inventory now overwrites `call["parameters"]` with the resolver output before asserting `ready`, so the documented `parameters` object is never read. Rewriting the runtime-execution.md example to `{"model": "default", "effort": "inherited"}`, the DIX shape the test exists to catch, leaves it green; the base version of the test fails on that mutation. | Assert the documented literal as written, substituting only its placeholders, so a default/inherited example fails. |
| LCR-14 | 💡 low | `tools/launch_preconditions.py:2291` | Only Codex exercises the judgment floor inside `resolve_cardless_rung`. Restricting it to `runtime == "codex"` survives `CardlessRungTests` and `IndependentJudgmentRouteTests`. Today's Claude floor changes nothing, so a recalibrated Claude floor would silently miss cardless planning, review and synthesis launches. | Add `test_a_claude_rung_applies_the_handed_judgment_floor` with a handed contract whose claude-code row is high/default. |
| LCR-15 | 💡 low | `references/judgment-routing.md:27` | No reader pins judgment-routing.md's obligations ("a coordinator's summary cannot replace or narrow them", "Return its artifact and verdict unchanged", the main-session floor rule) or the three skills' new `## Independent judgment routing` citations. Replacing the file with a two-line stub passes `test_lightweight_contract`, `test_runtime_execution_contract` and `test_launch_preconditions` (555 tests). | Add a staged-artifact reader, declared `prose-contract`, for those obligations and citations. |
| LCR-16 | 💡 low | `tools/protected_runtime_record.py:905` | The judgment ladder literal, previously only in `protected_codex`, is now copied into `protected_runtime_record` and `terminal_owner`, beside a fourth ordering in `resolve_judgment_route`. `_admit_judgment_pair` also re-implements `_explicit_selector`'s lookup and disagrees with it: a call with `parameters.model: null` and `model_selector: claude-opus-5-5` passes the selector check, then is refused as "below the required floor" although it names the exact floor pair. | Move the ladder into one `launch_preconditions` helper (e.g. `judgment_pairs_at_or_above`) used by all three consumers, and share one selector reader. |
| LCR-17 | 💡 low | `references/runtime-execution.md:47` | The judgment contract moved into `references/judgment-routing.md`, cited only from inside runtime-execution.md, so `invocation_files()` never measures it for impl-guide, start-impl or review-cycle, although its condition ("coordinating a cycle or preparing a final action") holds on every invocation of those skills. Counted, it would put the delivery family's 10% floor at 261,000 B, above the 257,000 B ceiling. | Make the condition genuinely conditional, or count the file on the mandatory path and take the ceiling decision to the operator. |
| LCR-18 | 💡 low | `references/judgment-routing.md:13` | The new `coordination` task-class row sets a minimum of `standard/default` (Sonnet 5 xhigh, Luna), while judgment-routing.md says the coordinator "may remain on the operator-selected model, including a newer cheaper model. Its model is neither a floor nor a default". An economy coordinator is both forbidden and permitted (plausible; prose contradiction). | State whether the operator-selected main session is exempt from the coordination row. |
| LCR-19 | 💡 low | `references/runtime-execution.md:639` | The unchanged mandatory sentence "the orchestrator runs the integrated whole-tree gate outside the delegated sandbox and owns its verdict" now conflicts with judgment-routing.md, which gives gate interpretation and final verdicts to a judgment owner the cheaper coordinator may not be. The range exposed it, and `DELEGATED_GATE_CLAUSES` pins the old wording (plausible; prose contradiction). | Name the gate owner resolved under `## Independent judgment routing` and update the pinned clause. |
| LCR-20 | 💡 low | `start-impl/SKILL.md:46` | Byte trims changed meaning. "Orchestrator implementation is not delegation and costs protected admission its writer evidence" became "Orchestrator writes need writer evidence", a consequence turned into a satisfiable-sounding obligation. "One read-only `codex exec` probe answered three one-line questions" became "Three `codex exec` questions", which reads as three runs, and the A/B arms and a provenance sentence were dropped. | Restore the consequence and the single-probe wording; take the bytes elsewhere or re-floor the ceiling. |
| LCR-21 | 💡 low | `references/judgment-routing.md:9` | The documented planner command `launch_preconditions.py rung --task-class planning --variant default` omits the parser's required `--runtime` and `--selectors` and exits 2 with an argparse error. | Spell the full command with `--runtime` and `--selectors`, and `--catalogue` for Codex. |
| LCR-22 | 💡 low | `CHANGELOG.md:8` | [15.4.0] omits two caller-visible contract changes: preflight inventories now need `runtime` (and a Codex `catalogue`), and `rung` emits the canonical `claude-opus-5-5` instead of the `opus` alias for final `model,effort` routes, which preflight then requires. | List both under Changed; for a 15.3.0 caller they are breaking. |
| LCR-23 | 💡 low | `tools/terminal_owner.py:644` | `_launched_pair_allowed` swallows every `ValueError`, so an unreadable retained catalogue (`{not json`) or advisory table is reported as "native owner does not meet the protected reasoning floor". Preflight's "unavailable or below the required floor" and the generic "invalid or ambiguous" refusal of a deliberately lowered floor conflate causes the same way. All fail closed; only diagnosis suffers. | Catch only the resolver's unavailability error, let parse errors propagate under their own names, and name the supplied pair and the allowed set in refusals. |
| LCR-24 | 💡 low | `tools/launch_preconditions.py:2290` | On Codex, `RUNG_VARIANT_REQUIRED` for `planning` still offers `standard/promoted` versus `high/default`, the pre-floor routes, although both variants now resolve to `high/promoted`; the message advertises a choice that no longer exists. | Build the message from the floor-resolved routes. |
| LCR-25 | 💡 low | `hooks/pre-commit:102` | `c80cca54` bumped version.txt and CHANGELOG while CLAUDE.md `Current state` stayed `15.3.0` until `494f9303`, so five consecutive commits, two of them "verify ... provenance" chores, fail `tests.test_version_consistency`. History is not bisectable on the gate, and the pre-commit hook admits a staged version bump whose copies disagree. | Add the version-copy agreement check to the pre-commit hook, or run the published block before each commit. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-01` | Which Claude pairs `tools.protected_runtime_record._admit_judgment_pair` admits for a claude-code launch under the protected envelope {required_reasoning_tier: high, start_profile: promoted} | `python3 -B -c 'import sys; sys.path.insert(0,"."); from tools.protected_runtime_record import _admit_judgment_pair as a, ProtectedAdmissionError as E; exec("def f(m, e):\n try:\n  a({\"runtime\": \"claude-code\", \"parameters\": {\"model\": m, \"effort\": e}}, {\"execution_runtime\": \"claude-code\", \"protected_dispatch\": {\"envelope\": {\"required_reasoning_tier\": \"high\", \"start_profile\": \"promoted\"}}})\n  return \"admitted\"\n except (E, ValueError):\n  return \"refused\"\n"); print([(m, e, f(m, e)) for m, e in (("claude-opus-5-5", "max"), ("claude-fable-5", "xhigh"), ("claude-opus-5-5", "xhigh"))])'` | [('claude-opus-5-5', 'max', 'refused'), ('claude-fable-5', 'xhigh', 'refused'), ('claude-opus-5-5', 'xhigh', 'refused')] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-02` | Exit code and first stderr token of `tools/protected_runtime_record.py --preflight` for an inventory whose selected call names no `runtime` (the `_admit_judgment_pair` refusal path through `_cli`). | `python3 -c "import sys,json,tempfile,subprocess; p=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); json.dump({'launch_calls':[{'id':'w','selected':True,'command':'agent()','parameters':{'model':'claude-opus-5-5','effort':'xhigh'},'proves':['accepted_model','accepted_effort','no_history_run_id','admitted_writer_owners','writer_terminal_evidence']}]},p); p.close(); r=subprocess.run([sys.executable,'tools/protected_runtime_record.py','--preflight',p.name],capture_output=True,text=True); print(r.returncode, (r.stderr.split() or ['none'])[0])"` | 1 Traceback |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-03` | produce_record's outcome for a new Claude verifier admission whose native record and admitted state carry claude-sonnet-5/xhigh, below the claude-code standard/promoted judgment floor | `python3 -B -c "import json,sys,tempfile; sys.path.insert(0,'.'); from pathlib import Path; from tests.test_protected_runtime_record import ProtectedRuntimeRecordTests as T; from tools.protected_runtime_record import produce_record, ProtectedAdmissionError; t=T('test_cross_runtime_handover_produces_one_validating_record'); d=Path(tempfile.mkdtemp()); v=t.write(d,'v',t.claude_native_records(model='claude-sonnet-5',effort='xhigh')); w=t.write(d,'w',t.codex_native_records(model='writer-model',effort='low')); s=t.state(t.CLAUDE_AGENT_ID,t.CODEX_SESSION_ID); s.update(verifier_resolved_model='claude-sonnet-5',verifier_resolved_effort='xhigh'); exec('try:\n r=json.loads(produce_record(\'claude\',v,s,writer_runtime=\'codex\',writer_native_path=w))[\'direct_launch_receipt\']\n print(\'minted\',r[\'accepted_model\'],r[\'accepted_effort\'])\nexcept ProtectedAdmissionError as e:\n print(\'refused\',e)')"` | minted claude-sonnet-5 xhigh |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-04` | Skill declarations that route `final` work without naming the independent judgment section, and files that state the floor as '`standard/promoted` or stronger' | `python3 -c 'import glob; B=chr(96); ps=sorted(glob.glob("*/SKILL.md")+glob.glob("references/*.md")); tx={p:open(p,encoding="utf-8").read() for p in ps}; print("declarations without the floor section:", [p for p in ps for para in tx[p].split("\n\n") if para.lstrip().startswith("**Runtime action declaration") and B+"final"+B in para and "Independent judgment routing" not in para]); print("standard/promoted-or-stronger floor text:", [p for p in ps if B+"standard/promoted"+B+" or stronger" in " ".join(tx[p].split())])'` — proxy: a paragraph opening '**Runtime action declaration' that names the backticked word final but lacks the substring 'Independent judgment routing', plus the backticked 'standard/promoted' followed by ' or stronger'; negative control: extended-code-review's declaration paragraph with ' and ## Independent judgment routing.' appended → not matched (False), and 'resolve every semantic agent at the resolved judgment floor through' → not matched (False) | declarations without the floor section: ['extended-code-review/SKILL.md', 'impl-guide/SKILL.md', 'impl-verify/SKILL.md', 'latest-changes-review/SKILL.md', 'learn-project/SKILL.md', 'outcome-review/SKILL.md', 'redo-code-review/SKILL.md', 'start-impl/SKILL.md', 'vault-review/SKILL.md'] ⏎ standard/promoted-or-stronger floor text: ['extended-code-review/SKILL.md', 'latest-changes-review/SKILL.md', 'learn-project/SKILL.md', 'redo-code-review/SKILL.md', 'references/review-areas.md', 'vault-review/SKILL.md'] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-05` | Whether the 'Think Before Coding — the orchestrator' paragraph of start-impl/SKILL.md still conditions the operator gate on unresolved choices | `python3 -c "import sys; from pathlib import Path; t=' '.join(Path(sys.argv[1]).read_text(encoding='utf-8').split()); s=t.index('**Think Before Coding — the orchestrator.**'); p=t[s:t.index('**Goal-Driven Execution — the orchestrator.**', s)]; print('unresolved choices reach an operator gate' in p)" start-impl/SKILL.md` — proxy: exact substring 'unresolved choices reach an operator gate' inside the whitespace-collapsed orchestrator Think Before Coding paragraph; negative control: start-impl/SKILL.md at a6da29e5 (git show a6da29e5:start-impl/SKILL.md saved to a scratch file, passed as argv[1]) → False | True |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-06` | Whether review-cycle's change-entry source-authoring paragraph, operator-brief/SKILL.md or references/review-cycle-change-entry.md routes source authoring to the independent judgment routing | `python3 -B -c "from pathlib import Path; import re; t=lambda s: any(n in s for n in ('Independent judgment routing','judgment-routing.md')); rc=Path('review-cycle/SKILL.md').read_text(); para=[p for p in re.split(r'\n\s*\n', rc) if 'author the source report with' in p]; print({'review-cycle source-authoring paragraph': [t(p) for p in para], 'operator-brief/SKILL.md': t(Path('operator-brief/SKILL.md').read_text()), 'references/review-cycle-change-entry.md': t(Path('references/review-cycle-change-entry.md').read_text())})"` — proxy: substring presence of 'Independent judgment routing' or 'judgment-routing.md' in the paragraph containing 'author the source report with' and in the two authoring files; negative control: the routing-only sentence 'When resolving execution, consume references/runtime-execution.md → ## Task-class routing policy' → False | {'review-cycle source-authoring paragraph': [False], 'operator-brief/SKILL.md': False, 'references/review-cycle-change-entry.md': False} |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-07` | Tests in tests/test_protected_runtime_record.py that reach each new refusal branch of _admit_judgment_pair/preflight_launch, plus a status:ready Codex CLI-catalogue admission and refusal. | In a scratch worktree at HEAD, apply each mutation alone to tools/protected_runtime_record.py and run python3 -m unittest tests.test_protected_runtime_record tests.test_full_measurements_contract tests.test_inner_redispatch; confirm each run fails. (a) `if runtime != declared_runtime:` -> `if False:`; (b) `if any(named) and named != pair:` -> `if False:`; (c) the `raise ProtectedAdmissionError("protected judgment launch envelope is malformed")` line -> `envelope = {}`; (d) the `raise ProtectedAdmissionError("protected launch execution_context is malformed")` line -> `context = {}`; (e) insert `allowed.append(pair)` right after `transport, catalogue = "cli", listing`; (f) replace the `codex_preflight(str(data.get("version", "")), catalogue, *pair)` line with `pass`. | no such test exists (every mutation survives: (a) Ran 115 tests in 60.941s OK; (b) Ran 115 tests in 82.892s OK; (c) Ran 115 tests in 89.330s OK; (d) Ran 115 tests in 79.085s OK; (e) Ran 115 tests in 76.170s OK; (f) Ran 115 tests in 104.714s OK) |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-08` | Result of `tools/protected_runtime_record.py --preflight` for a claude-code claude-opus-5-5/xhigh inventory run under LC_ALL=en_US.ISO8859-1 (the contract read in `_admit_judgment_pair`). | `python3 -c "import sys,os,json,tempfile,subprocess; p=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); json.dump({'launch_calls':[{'id':'w','selected':True,'runtime':'claude-code','command':'agent()','parameters':{'model':'claude-opus-5-5','effort':'xhigh'},'proves':['accepted_model','accepted_effort','no_history_run_id','admitted_writer_owners','writer_terminal_evidence']}]},p); p.close(); e={k:v for k,v in os.environ.items() if k!='PYTHONUTF8'}; e.update(LC_ALL='en_US.ISO8859-1',LANG='en_US.ISO8859-1'); r=subprocess.run([sys.executable,'tools/protected_runtime_record.py','--preflight',p.name],capture_output=True,text=True,env=e); print(r.returncode, json.loads(r.stdout)['status'] if r.stdout else r.stderr.strip())"` | 1 BLOCKED: protected judgment launch pair is unavailable or below the required floor standard/promoted |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-09` | Which Claude pairs `tools.protected_runtime_record._admit_judgment_pair` admits under the envelope {reasoning_tier: high, required_reasoning_tier: standard, start_profile: default} | `python3 -B -c 'import sys; sys.path.insert(0,"."); from tools.protected_runtime_record import _admit_judgment_pair as a, ProtectedAdmissionError as E; exec("def f(m, e):\n try:\n  a({\"runtime\": \"claude-code\", \"parameters\": {\"model\": m, \"effort\": e}}, {\"execution_runtime\": \"claude-code\", \"protected_dispatch\": {\"envelope\": {\"reasoning_tier\": \"high\", \"required_reasoning_tier\": \"standard\", \"start_profile\": \"default\"}}})\n  return \"admitted\"\n except (E, ValueError):\n  return \"refused\"\n"); print([(m, e, f(m, e)) for m, e in (("claude-opus-5-5", "xhigh"), ("claude-opus-5-5", "max"))])'` | [('claude-opus-5-5', 'xhigh', 'admitted'), ('claude-opus-5-5', 'max', 'admitted')] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-10` | Whether the 'Goal-Driven Execution — the orchestrator' paragraph of start-impl/SKILL.md states a verifiability condition | `python3 -c "import sys; from pathlib import Path; t=' '.join(Path(sys.argv[1]).read_text(encoding='utf-8').split()); s=t.index('**Goal-Driven Execution — the orchestrator.**'); p=t[s:t.index('bias toward caution', s)]; print('verif' in p.lower())" start-impl/SKILL.md` — proxy: case-insensitive substring 'verif' inside the whitespace-collapsed orchestrator Goal-Driven Execution paragraph; negative control: start-impl/SKILL.md at a6da29e5 (git show a6da29e5:start-impl/SKILL.md saved to a scratch file, passed as argv[1]) → True | False |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-11` | The semantic review task-class row and redo-code-review's seeded-defect paragraph: whether they define escalation when the review already runs at the runtime's top rung | `python3 -c 't=open("references/runtime-execution.md",encoding="utf-8").read(); r=open("redo-code-review/SKILL.md",encoding="utf-8").read(); print([l for l in t.splitlines() if l.startswith(chr(124)+" semantic review "+chr(124))]); print([" ".join(p.split()) for p in r.split("\n\n") if "seeded defect" in p])'` — proxy: the redo-code-review paragraph containing the substring 'seeded defect' (the table row is selected structurally by its first cell); negative control: the same paragraph selector on extended-code-review/SKILL.md → [] | ['&#124; semantic review &#124; `standard/promoted`, `final`, domain-capable; seeded-defect miss requires fresh stronger review. &#124;'] ⏎ ['Before accepting a clean fresh result, check an orchestrator-held seeded defect through the same protected lens without revealing it in the worker brief. A miss invalidates `clean`, records the miss, and triggers one fresh stronger semantic review while the prior audit remains unread. If the protected capability is unavailable, report `BLOCKED`; never downgrade or continue to comparison.'] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-12` | A collect-level test in tests/test_terminal_owner.py that asserts 'native owner does not meet the protected reasoning floor' for an owner launched below its package profile's original floor. | In a scratch worktree at HEAD, insert the line `    return True` as the first statement after the docstring of `_launched_pair_allowed` in tools/terminal_owner.py and run python3 -m unittest tests.test_terminal_owner tests.test_terminal_effect_gate; confirm it fails. | no such test exists (mutation survives: Ran 62 tests in 947.695s OK) |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-13` | Outcome of ExplicitLaunchSelectorTests.test_the_documented_inventory_is_ready_and_blocks_without_its_selectors, run in-process after the documented parameters object in references/runtime-execution.md is rewritten to default/inherited. | `python3 -B -c 'import io, re, sys, unittest; sys.path.insert(0, "."); import tests.test_full_measurements_contract as m; orig = m.text; hits = []; pattern = r"\"parameters\": \{[^}]*\}"; mutant = "\"parameters\": {\"model\": \"default\", \"effort\": \"inherited\"}"; m.text = lambda p: (hits.append(len(re.findall(pattern, orig(p)))) or re.sub(pattern, mutant, orig(p))) if p.endswith("runtime-execution.md") else orig(p); r = unittest.TextTestRunner(stream=io.StringIO()).run(m.ExplicitLaunchSelectorTests("test_the_documented_inventory_is_ready_and_blocks_without_its_selectors")); print("documented parameters rewritten to default/inherited:", hits, "-> test", "passes (mutant survives)" if r.wasSuccessful() else "fails (mutant killed)")'` — proxy: the regex "parameters": \{[^}]*\} locates the documented parameters object to rewrite (hits shows exactly one match); negative control: the string '"command": "agent(prompt, {label, phase, model, effort})", "proves": ["accepted_model"]' → [] (no match) | documented parameters rewritten to default/inherited: [1] -> test passes (mutant survives) |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-14` | tests.test_launch_preconditions.CardlessRungTests.test_a_claude_rung_applies_the_handed_judgment_floor (future test) | in a scratch worktree at HEAD (git worktree add --detach <wt> 80acfe96), in tools/launch_preconditions.py function resolve_cardless_rung replace the line `    if route.authority == "final":` with `    if route.authority == "final" and runtime == "codex":` and run python3 -m unittest tests.test_launch_preconditions.CardlessRungTests tests.test_launch_preconditions.IndependentJudgmentRouteTests; confirm it fails | no such test exists (mutation survives: Ran 34 tests in 1.397s ... OK) |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-15` | The named future test JudgmentRoutingContractTests (staged-artifact reader of judgment-routing.md obligations and the three skills' `## Independent judgment routing` citations) | in a scratch worktree at HEAD, replace the whole content of references/judgment-routing.md with '# Coordination and judgment owners\n\nRead when coordinating a cycle.\n' and run python3 -m unittest tests.test_lightweight_contract tests.test_runtime_execution_contract tests.test_launch_preconditions; confirm it fails | no such test exists (mutation survives: Ran 555 tests in 263.058s OK) |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-16` | which of the three launch modules hard-code the judgment ladder literal, and preflight_launch's result for a call whose parameters hold null model/effort and whose model_selector/effort_selector hold the floor pair | `python3 -B -c 'import sys, inspect; sys.path.insert(0,"."); import tools.protected_codex as A, tools.protected_runtime_record as B, tools.terminal_owner as C; lit=", ".join(str(t).replace(chr(39),chr(34)) for t in [("standard","promoted"),("high","default")]); out={"ladder_literal_in":sorted(m.__name__ for m in (A,B,C) if lit in inspect.getsource(m))}; call={"id":"v","selected":True,"command":["verifier"],"runtime":"claude-code","parameters":{"model":None,"effort":None},"model_selector":"claude-opus-5-5","effort_selector":"xhigh","proves":["accepted_model","accepted_effort","no_history_run_id","admitted_writer_owners","writer_terminal_evidence"]}; exec("try:\n out[\"null_selector_preflight\"]=B.preflight_launch({\"launch_calls\":[call]})[\"status\"]\nexcept B.ProtectedAdmissionError as e:\n out[\"null_selector_preflight\"]=str(e)"); print(out)'` — proxy: ladder_literal_in lists modules whose source contains the substring `("standard", "promoted"), ("high", "default")`; null_selector_preflight is an exact structural reading; negative control: inspect.getsource(tools.launch_preconditions) → False (not matched) | {'ladder_literal_in': ['tools.protected_codex', 'tools.protected_runtime_record', 'tools.terminal_owner'], 'null_selector_preflight': 'protected judgment launch pair is unavailable or below the required floor standard/promoted'} |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-17` | Whether references/judgment-routing.md is on the measured mandatory path (invocation_files) of impl-guide, start-impl and review-cycle | `python3 -B -c "import sys; sys.path.insert(0,'.'); from tests.test_skill_behaviour import invocation_files; print([(s, any(p.name == 'judgment-routing.md' for p in invocation_files(s))) for s in ('impl-guide','start-impl','review-cycle')])"` | [('impl-guide', False), ('start-impl', False), ('review-cycle', False)] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-18` | The task-class `coordination` row and judgment-routing.md's coordinator-model paragraph | `python3 -c 't=open("references/runtime-execution.md",encoding="utf-8").read().split("## Task-class routing policy")[1].split("\n## ")[0]; j=open("references/judgment-routing.md",encoding="utf-8").read(); print([l for l in t.splitlines() if l.startswith(chr(124)+" coordination "+chr(124))]); print([" ".join(p.split()) for p in j.split("\n\n") if "operator-selected" in p])'` — proxy: the judgment-routing.md paragraph containing the substring 'operator-selected' (the row is selected structurally by its first cell inside the Task-class section); negative control: the same paragraph selector on references/runtime-execution.md → [] | ['&#124; coordination &#124; `standard/default`, `advisory`; scheduling and exact evidence transport, no semantic verdict. &#124;'] ⏎ ["The coordinator may remain on the operator-selected model, including a newer cheaper model. Its model is neither a floor nor a default for children. Resolve every child by task class and pass explicit model and effort when supported. A newer model's availability alone proves no judgment capability; preserve the calibrated floor until it is deliberately updated."] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-19` | Whether runtime-execution.md's delegated whole-tree gate paragraph assigns the gate verdict to the orchestrator, and whether it names a judgment owner | `python3 -c 'p=[" ".join(x.split()) for x in open("references/runtime-execution.md",encoding="utf-8").read().split("\n\n") if "whole-tree gate" in x and "delegated sandbox" in x]; print([("owns its verdict" in x, "judgment" in x) for x in p])'` — proxy: the paragraph containing both 'whole-tree gate' and 'delegated sandbox', tested for the substrings 'owns its verdict' and 'judgment'; negative control: the input 'A delegated runtime does not take the whole-tree verdict; the orchestrator runs the integrated whole-tree gate outside the delegated sandbox, and a gate owner resolved under Independent judgment routing interprets it.' → [(False, True)] | [(True, False)] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-20` | Presence of the trimmed sentences 'Orchestrator writes need writer evidence.' in start-impl/SKILL.md and 'Three `codex exec` questions' in references/runtime-execution.md | `python3 -c "import sys; from pathlib import Path; s=' '.join(Path(sys.argv[1]).read_text(encoding='utf-8').split()); r=' '.join(Path(sys.argv[2]).read_text(encoding='utf-8').split()); print('Orchestrator writes need writer evidence.' in s, 'Three '+chr(96)+'codex exec'+chr(96)+' questions' in r)" start-impl/SKILL.md references/runtime-execution.md` — proxy: two exact substrings in the whitespace-collapsed files; negative control: both files at a6da29e5 (git show a6da29e5:<path> saved to scratch files, passed as argv[1] and argv[2]) → False False | True True |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-21` | Required options of the real `launch_preconditions.py rung` parser that are absent from each inline-code rung command in references/judgment-routing.md. | `python3 -c "import sys, argparse, shlex, unittest; sys.path.insert(0,'.'); from tools import launch_preconditions as lp; from markdown_it import MarkdownIt; doc=sys.argv[1]; spans=[c.content for t in MarkdownIt().parse(open(doc,encoding='utf-8').read()) if t.type=='inline' for c in (t.children or []) if c.type=='code_inline' and 'launch_preconditions.py rung' in c.content]; cap={}; argparse.ArgumentParser.parse_args=lambda self, *a, **k: (cap.setdefault('p', self), {}['stop']); unittest.TestCase().assertRaises(KeyError, lp._rung_main, []); req=sorted(o for a in cap['p']._actions if a.required for o in a.option_strings); print(len(spans), 'rung span(s) in', doc, 'required:', req); [print(repr(s), 'missing:', sorted(r for r in req if r not in [w.split('=')[0] for w in shlex.split(s)])) for s in spans]" references/judgment-routing.md` — proxy: CommonMark inline code spans containing the substring 'launch_preconditions.py rung'; negative control: impl-verify/SKILL.md (whose code span invokes launch_preconditions.py --expected-base, not rung) → 0 rung span(s) in impl-verify/SKILL.md required: ['--runtime', '--selectors', '--task-class'] | 1 rung span(s) in references/judgment-routing.md required: ['--runtime', '--selectors', '--task-class'] ⏎ 'launch_preconditions.py rung --task-class planning --variant default' missing: ['--runtime', '--selectors'] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-22` | Whether the CHANGELOG.md [15.4.0] section mentions the preflight inventory requirement and the rung `arguments` change. | `python3 -c "s=open('CHANGELOG.md',encoding='utf-8').read().split('## [15.4.0]')[1].split(chr(10)+'## [')[0]; print(['inventor' in s, 'arguments' in s])"` — proxy: substrings 'inventor' and 'arguments' inside the CHANGELOG.md [15.4.0] section; negative control: the same reading over the [15.3.0] section → [False, False] | [False, False] |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-23` | Return value of `tools.terminal_owner._launched_pair_allowed` for a codex owner gpt-6-astra/ultra whose retained catalogue file holds '{not json'. | `python3 -c "import sys,tempfile; sys.path.insert(0,'.'); from types import SimpleNamespace as N; from tools.terminal_owner import _launched_pair_allowed as f; p=tempfile.NamedTemporaryFile('w',suffix='.json',delete=False); p.write('{not json'); p.close(); m=N(terminal_package_context=N(start_profile='default')); md={'execution_runtime':'codex','catalogue':p.name}; pair=('gpt-6-astra','ultra'); r=[]; exec('try: r.append(f(md,m,pair))\nexcept Exception as e: r.append(type(e).__name__)'); print(r[0])"` | False |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-24` | the RUNG_VARIANT_REQUIRED refusal resolve_cardless_rung raises for task class planning on runtime codex with no variant | `python3 -B -c "import sys; sys.path.insert(0,'.'); import tools.launch_preconditions as L; k=dict(task_class='planning', runtime='codex', selectors='model,effort'); exec('try:\n L.resolve_cardless_rung(L.RUNTIME_EXECUTION_CONTRACT.read_text(), **k)\nexcept ValueError as e:\n print(e)')"` | RUNG_VARIANT_REQUIRED: 'planning' names 2 routes by role or condition; pass --variant default (`standard/promoted`, `final`) or --variant high (`high/default`, `final`, for architecture/security/lifecycle redesign) |
| `docs/audits/latest-changes-review-20261004-0902.md#LCR-25` | Exit status of hooks/pre-commit on a staged version bump whose copies disagree (the missing commit-time version-agreement guard). | in a scratch worktree at HEAD (git worktree add --detach <wt> HEAD): write 15.4.1 to version.txt, insert a '## [15.4.1] - 2026-10-04' heading plus one bullet above the '## [15.4.0' entry of CHANGELOG.md, run git add version.txt CHANGELOG.md, then from the worktree root run bash hooks/pre-commit and print its exit status; confirm it refuses | no such guard (mutation admitted: 'hook rc=0', while python3 -m unittest tests.test_version_consistency on the same staged tree prints 'Ran 32 tests in 0.524s' / 'FAILED (failures=1)' with version copies disagree: {'version.txt': '15.4.1', 'CHANGELOG.md (newest entry)': '15.4.1', 'CLAUDE.md (Current state)': '15.4.0'}) |

## Quality-gate evidence

Run by an independent reviewer in a detached worktree at `80acfe96` (Python 3.14.5):

- `python3 tools/concurrent_test_run.py` — on a quiet host: `Ran 4640 tests in 2033.3s across 94 modules (0 failed)`, exit 0. A first run under host load average 340–560 (nine reviewers running suites at once) exited 1 with four per-module 1800 s timeouts and three timing failures in `test_protected_measurement`, all in modules this range does not touch.
- Coverage floors on that combined dataset, all exit 0: `finding_guard` 94% (91), `tools/*` 87% (83), `scratch_workspace` 88% (83), `review-cycle-phase-contract` 88% (85), `learning_report_guard` 98% (95).
- `python3 references/finding_guard.py check --root . --base HEAD` — `ok (1224 findings, 1282 cards, 45 open)`.
- `skill_payload_budget.py` exit 0 (largest `review-cycle/SKILL.md` 47,974 B, 26 B under the target, exit-zero warning); `ruff format --check`, `ruff check`, `mypy`, `shellcheck --severity=error` all exit 0.
- None of these gates fails on any finding above; every one of them is green while all 25 are present.

## Diff review evidence

```json
{
 "comment_decisions": [
  {
   "decision": "Records the measured OP-05/F-30 and IV-01 defect class and why the rule's third arm was widened; unchanged by this range.",
   "judgment": "legitimate-why",
   "lines": 19,
   "path": "tests/test_falsifiable_card_contract.py",
   "start": 5183
  },
  {
   "decision": "Explains the length-based Node title vocabulary and the subtestsFailed ancestor invariant measured on Node v22; unchanged by this range.",
   "judgment": "legitimate-why",
   "lines": 54,
   "path": "tests/test_runtime_execution_contract.py",
   "start": 3148
  },
  {
   "decision": "States why the classification pin asserts membership rather than equality and carries no count; unchanged by this range.",
   "judgment": "legitimate-why",
   "lines": 13,
   "path": "tests/test_skill_behaviour.py",
   "start": 4256
  },
  {
   "decision": "Documents the trust boundary of the Codex calibration collapse; content unchanged, shifted by the inserted resolve_judgment_route.",
   "judgment": "legitimate-why",
   "lines": 12,
   "path": "tools/launch_preconditions.py",
   "start": 719
  }
 ],
 "judgments": [
  {
   "decision": "needs-change",
   "evidence": "tools/protected_runtime_record.py feeds the package start_profile into the judgment floor, so a Claude envelope required_reasoning_tier=high with start_profile=promoted refuses every pair including claude-opus-5-5/max (LCR-01), and reasoning_tier is ignored when required_reasoning_tier is present (LCR-09).",
   "rule": "Think Before Coding",
   "subject": "tools/protected_runtime_record.py _admit_judgment_pair"
  },
  {
   "decision": "needs-change",
   "evidence": "The judgment route ladder literal now lives in tools/protected_codex.py, tools/protected_runtime_record.py and tools/terminal_owner.py, and the selector lookup copied into _admit_judgment_pair disagrees with _explicit_selector for a null parameter plus model_selector (LCR-16).",
   "rule": "Simplicity First",
   "subject": "tools/protected_runtime_record.py, tools/terminal_owner.py, tools/protected_codex.py route ladder"
  },
  {
   "decision": "needs-change",
   "evidence": "Byte trimming in start-impl/SKILL.md moved competing-interpretation authority from the operator gate to a planning owner (LCR-05), replaced the verifiability launch rule with approval (LCR-10), and dropped measured facts and provenance in references/runtime-execution.md (LCR-20).",
   "rule": "Surgical Changes",
   "subject": "start-impl/SKILL.md and references/runtime-execution.md byte trims"
  },
  {
   "decision": "needs-change",
   "evidence": "The published gate passes (4640 tests, 0 failed) yet six new _admit_judgment_pair refusal mutations survive tests/test_protected_runtime_record.py (LCR-07), _launched_pair_allowed returning True survives tests/test_terminal_owner.py (LCR-12), and the Claude half of the cardless floor survives tests/test_launch_preconditions.py (LCR-14).",
   "rule": "Goal-Driven Execution",
   "subject": "tests/test_protected_runtime_record.py, tests/test_terminal_owner.py, tests/test_launch_preconditions.py"
  }
 ],
 "measurement": {
  "base": "a6da29e5575adbe5139c72a0e74b81ca1c172ac2",
  "changed_paths": [
   {
    "base": {
     "blob_oid": "8f20738419ea300826c86585d8149f7ef9bef629",
     "bytes": 232177,
     "sha256": "5e366bc8a5e6178b3327e6711f88f6cca29b4ce6dfa9d17dae3f9bdd23c5c1fd"
    },
    "head": {
     "blob_oid": "eed753a4ac094b02ec85442c8ae27a8a0e0137cb",
     "bytes": 232755,
     "sha256": "99fac1ec24f5e6a8628fd7adc6cb0365ec8bd68a2e61b1f96637f171360572c5"
    },
    "old_path": "CHANGELOG.md",
    "path": "CHANGELOG.md",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "bf289cb1bbccd716d389ac29cfb838cc3f0c2b56",
     "bytes": 72228,
     "sha256": "e3b495e5fdcf4efee92150135a386947606760a22e6ff1cc895eaf32be146d57"
    },
    "head": {
     "blob_oid": "e6b1d9b233b08b967956e9d1bb716463d04966f4",
     "bytes": 72515,
     "sha256": "58c3f4c9e4aa8a88eb570da78d2025a4e36e7e0a92db3e4ba49b92ceca3fa93c"
    },
    "old_path": "CLAUDE.md",
    "path": "CLAUDE.md",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "6620d184fdb3647a6ce99396c298c2ed4d0c5230",
     "bytes": 47927,
     "sha256": "4572edd14cf9d93fdf10e6e57a24a86b9e046a09fb934297002dd1b018819dfd"
    },
    "head": {
     "blob_oid": "74ca1ea4ae8e6a53e4beabd699748cf2c31fa32a",
     "bytes": 47935,
     "sha256": "b5276303b4377ca7ef029b2b05b5961461805e763338f46a1d54298bd23385a1"
    },
    "old_path": "impl-guide/SKILL.md",
    "path": "impl-guide/SKILL.md",
    "status": "M"
   },
   {
    "base": null,
    "head": {
     "blob_oid": "a2922cf1dd4ad935d08dca024b8bd9c9ea19ba8f",
     "bytes": 3049,
     "sha256": "430d720776785939093b1fbccd324d9660cfbbb6fc50fc5b6cb191a44342ba76"
    },
    "old_path": null,
    "path": "references/judgment-routing.md",
    "status": "A"
   },
   {
    "base": {
     "blob_oid": "d190356cd7857afce9b76c45fc8df68e40b24901",
     "bytes": 84487,
     "sha256": "1621dffdde2582d6409d679c8bcc3a9e6e931a58c965ec0503840ac134063451"
    },
    "head": {
     "blob_oid": "bd8894734ce8c7f42c1a064ceee9a60e968f417d",
     "bytes": 84299,
     "sha256": "bc94f18d1eec682e0e217750251cf97190899a8af5e0e508720e6a35e0bab1b5"
    },
    "old_path": "references/runtime-execution.md",
    "path": "references/runtime-execution.md",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "127e94aa1718400706182e3c1d1cbe13e21ab4cb",
     "bytes": 47999,
     "sha256": "fd0c18c0db0fac2b74a85ece17a0f0f5da2df8506af52cff09853f9d4f03406f"
    },
    "head": {
     "blob_oid": "f2a3e1268a21b3134ef18d4a7e2edf1cafdf8d4b",
     "bytes": 47974,
     "sha256": "aa69a08a6bbae6d17ec28ee0e0ca2e87052750601cbf74d2262d0556ea8fd00b"
    },
    "old_path": "review-cycle/SKILL.md",
    "path": "review-cycle/SKILL.md",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "cdc69eceaaa45513aefc57b6e13c38c3a47c37f2",
     "bytes": 47988,
     "sha256": "344c6c478347bcc6538fb81ec6e8ba85d25b1b6dc1f7c6ce02a1cebd81b99ed0"
    },
    "head": {
     "blob_oid": "1d4874118f418759e5460f5ed917600ca0edc8f2",
     "bytes": 47972,
     "sha256": "960970f8cef844e1123a95f86ef1b2a1fec7314c0f4bc243cf779f805d0c7e62"
    },
    "old_path": "start-impl/SKILL.md",
    "path": "start-impl/SKILL.md",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "74eeb4d0b2119cd61a482d0bdd757a0ee7f47ca2",
     "bytes": 113015,
     "sha256": "ea5ea4ffe39a22e3a91ae26f053be0791ccfc4d908c483b5602e613b88e22765"
    },
    "head": {
     "blob_oid": "98e649cedd89a7a4d8cbe222f1a5b30381c377da",
     "bytes": 113462,
     "sha256": "ae23ba518dcd19e22df8deb55fb7a8f8523f8e3da13ae4151c0d7e039c4e4e8b"
    },
    "old_path": "tests/fixtures/skill-behaviour/context-budget.json",
    "path": "tests/fixtures/skill-behaviour/context-budget.json",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "df52d0583a464c45432a0e420670ec4fe6c96025",
     "bytes": 88927,
     "sha256": "2e95fefbe8964f9893322b4c1eee6e1d111fc8bdf499b4eff8a0b0d45901d162"
    },
    "head": {
     "blob_oid": "7ecc9e727271655780b61f173cafca9afc6610bc",
     "bytes": 88935,
     "sha256": "4ce5ace69a141b50705584632bb6414f4219c1cea965d02aa5ce334358048ca6"
    },
    "old_path": "tests/test_codex_thread.py",
    "path": "tests/test_codex_thread.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "f840fbdb88bc0ef381f2c0c91ce256f33f07efe0",
     "bytes": 270209,
     "sha256": "e0acc62c2967150dfa47c39b33b08102275aff2b8422ed9f67635f9f63419127"
    },
    "head": {
     "blob_oid": "fc74154049858cb1168f338d666fa6bd56990d2b",
     "bytes": 270149,
     "sha256": "660c4f969077de1982f0a768ca9ef9c73006fec77e4dd8ac9a22e1a36211bafb"
    },
    "old_path": "tests/test_falsifiable_card_contract.py",
    "path": "tests/test_falsifiable_card_contract.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "f2c16956187d8629d12a838503c881b8e4f3400e",
     "bytes": 25044,
     "sha256": "6ca569138dce83e10cb10c7c79d767c6cb0baa7d5aa6fe592c9819b0932f0640"
    },
    "head": {
     "blob_oid": "55d32db2eaaad1c7e2966ea71e6a8eee1c46843d",
     "bytes": 25430,
     "sha256": "dce53aa73dba7622781110a42c714077de9823775e84d5994e76ea3430a87e3c"
    },
    "old_path": "tests/test_full_measurements_contract.py",
    "path": "tests/test_full_measurements_contract.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "762de5bb1240e22aacec110b850d5f06051172b7",
     "bytes": 65049,
     "sha256": "fe8d2d6495739d6fc6502321472af9798eeb8632abb330573499846ec0a01b1f"
    },
    "head": {
     "blob_oid": "1b4f9be245fdd8b99e5287790736724e5f4fd0ae",
     "bytes": 65261,
     "sha256": "90f873ce3f319079076f71979b2e46487cd4e279eeaeede78b10a7157f4a7540"
    },
    "old_path": "tests/test_inner_redispatch.py",
    "path": "tests/test_inner_redispatch.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "d31bab09af54c127ac2e575e0bd293c67e4ff759",
     "bytes": 132727,
     "sha256": "b340620ec7aac59ab8b644fb54d5e40afd84275de6e99b482957cbf5928d1cdd"
    },
    "head": {
     "blob_oid": "6c9c73a5ff929e33e0c8cd2f3c18dc942c504fb7",
     "bytes": 142026,
     "sha256": "2378321a276e885ffc72761fbea2f2a52eba05ed226cfab70aa1c8ff220f9534"
    },
    "old_path": "tests/test_launch_preconditions.py",
    "path": "tests/test_launch_preconditions.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "a3b1af44a827b16aa2dce29910d40e73c023ee7b",
     "bytes": 13270,
     "sha256": "660d12d564911ed0295283a11372c6190fc6768e8bae2a293f56d48d48334aba"
    },
    "head": {
     "blob_oid": "1b58abfa004ebdc77f85641c6ec6cc57e4b01cab",
     "bytes": 16394,
     "sha256": "be4e26b60a47835237b80998ebb331abf242cb8762a369eaac42a336429dac89"
    },
    "old_path": "tests/test_protected_codex_flow.py",
    "path": "tests/test_protected_codex_flow.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "f1b0d7caafe903d7fd799d9d8c80900e2cecd7ca",
     "bytes": 97657,
     "sha256": "cc76028ac9388c87298baa80f4ebe4a0fe62e2952b311e849fa0677a0885037b"
    },
    "head": {
     "blob_oid": "78e19fee0dae223c0b6958fdce2de8d892686f36",
     "bytes": 103204,
     "sha256": "b8fedec265f486971ba42a2b3ce97f395c319629267d0d1550beed35540ad8e4"
    },
    "old_path": "tests/test_protected_runtime_record.py",
    "path": "tests/test_protected_runtime_record.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "294d121d96affd0dc80968538d62409eab0ca70d",
     "bytes": 63348,
     "sha256": "5eb09fd0f0834a6c1da4de323911b56a5cc8661076bd1e754abf66acb199998e"
    },
    "head": {
     "blob_oid": "9c8ba1c52472778a5f49ead9dbb8a4aff9ebfb59",
     "bytes": 63336,
     "sha256": "a3edf49c2acea6adf6d6b04f6f6895fe6217e6da06c1a42488f1cd62a102f723"
    },
    "old_path": "tests/test_review_cycle_change_brief_contract.py",
    "path": "tests/test_review_cycle_change_brief_contract.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "52aaa205f0f6595d06ff61d55d02d75f77722254",
     "bytes": 632312,
     "sha256": "f4d9ccac83e5415d8fe6e61269faa78121f1477c003de52b18177e26a6e09a76"
    },
    "head": {
     "blob_oid": "c7c491858bc72a4ad9f9f858875c8baa73350776",
     "bytes": 632633,
     "sha256": "dd52d27ec116177cd41ea2188bc2d56a0ca6d7efcc745c69b5a76dfd2e5921a1"
    },
    "old_path": "tests/test_runtime_execution_contract.py",
    "path": "tests/test_runtime_execution_contract.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "d8467af45806316a1e5803250149aea94aa428ba",
     "bytes": 497238,
     "sha256": "7e23793029ff147d6703e143c2f604548026bc8c39fe40931de8a11ee5a9e199"
    },
    "head": {
     "blob_oid": "24d9434a9d853f83020296b8004fced6509af734",
     "bytes": 496440,
     "sha256": "bce25e488a9b1a9a817f48ae1c0c9f9100b0d12ee7b575b093742a9fddacfebb"
    },
    "old_path": "tests/test_skill_behaviour.py",
    "path": "tests/test_skill_behaviour.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "73aeab544d7ad3e642950e2a6092794baaa0539c",
     "bytes": 94409,
     "sha256": "62448c2847b2b4dcef33d055b9e9c23b6e8d3a1ed93d8dbfa11773484ab44b43"
    },
    "head": {
     "blob_oid": "4430ff5646b6ba7cf10b66597a44049c44e9aefd",
     "bytes": 96049,
     "sha256": "e521f339d43c4eb1d69b82f6cfd96c6c2b360a9af2f79e867f749d7ee10f51bd"
    },
    "old_path": "tests/test_terminal_owner.py",
    "path": "tests/test_terminal_owner.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "da98b01470e82504c3bfe526a65aa4d0c16df63c",
     "bytes": 116910,
     "sha256": "d56f0bfdfab52baba6a29639a2b4c01547b72548f22fc1f47bd99faedd007023"
    },
    "head": {
     "blob_oid": "c748aa24c0f0c8c4024c94e095027c8e33c08dd9",
     "bytes": 120183,
     "sha256": "7d4468214488f3000dff39f654788ee60a5a46af89fbc10979253cfb404cdcf5"
    },
    "old_path": "tools/launch_preconditions.py",
    "path": "tools/launch_preconditions.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "71e2e65cc9a9ec2eed025efee3ac6ba2ea404d79",
     "bytes": 16368,
     "sha256": "a108cd2fde03cd2c9943bbab23bf4c4133a79fac688381f7b07e2825f853416f"
    },
    "head": {
     "blob_oid": "c448b144477c5ed3808ccd978067eca64d58ce08",
     "bytes": 16342,
     "sha256": "7bbdc83ac9ac87ab3058e9d3a2782ddd0c0ef92ee22e33622c51a4c6e0c2cc62"
    },
    "old_path": "tools/protected_codex.py",
    "path": "tools/protected_codex.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "f12fcee14d951972f0bfe6e2fcbeb59043665c0b",
     "bytes": 86588,
     "sha256": "d36f434565fee4d5f6d5f7aeb70d6aaecadd4b13aa152f5b69643dc8c2570817"
    },
    "head": {
     "blob_oid": "0665abd40f384043e66753fc6ac65ad2e2ab13e9",
     "bytes": 91156,
     "sha256": "1b5dd6811f3f91734c39ea2fedd6631f4a98f845b01f83d4654faabd61faa34b"
    },
    "old_path": "tools/protected_runtime_record.py",
    "path": "tools/protected_runtime_record.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "1c3c770a71c8d1752d8147e9bd32b59b3a9c3123",
     "bytes": 72187,
     "sha256": "78462b490620757dd17b8aa31fbc88c602fa9f2c0caec12fbbb4109c1d887e52"
    },
    "head": {
     "blob_oid": "135caa9c9eeb8a29fd8169af2e138322e4c4da14",
     "bytes": 72637,
     "sha256": "17e8ece13f95b12cf7cc344add21fc7e2890b6b0b7912e30a227e99ede298329"
    },
    "old_path": "tools/terminal_owner.py",
    "path": "tools/terminal_owner.py",
    "status": "M"
   },
   {
    "base": {
     "blob_oid": "5ff58dbcd684d17e51f1c92dc694dff26e8feac1",
     "bytes": 7,
     "sha256": "c36f9423b857f7132f85de72265467c012b8f151b2a0e53c6f345efe37c1c20b"
    },
    "head": {
     "blob_oid": "c915b5db730b86ee3abcf54faf09343a2a95d396",
     "bytes": 7,
     "sha256": "959e72b86645360fe0e50d549fbd14d1ad9eca6d9cc6ec321fdd1d3967a8a2c3"
    },
    "old_path": "version.txt",
    "path": "version.txt",
    "status": "M"
   }
  ],
  "changed_source": [
   {
    "head": {
     "blob_oid": "7ecc9e727271655780b61f173cafca9afc6610bc",
     "bytes": 88935,
     "sha256": "4ce5ace69a141b50705584632bb6414f4219c1cea965d02aa5ce334358048ca6"
    },
    "metrics": {
     "code_lines": 2029,
     "comment_lines": 58,
     "comment_to_code": "58/2029",
     "longest_comment_block": {
      "end": 266,
      "lines": 7,
      "start": 260
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_codex_thread.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "fc74154049858cb1168f338d666fa6bd56990d2b",
     "bytes": 270149,
     "sha256": "660c4f969077de1982f0a768ca9ef9c73006fec77e4dd8ac9a22e1a36211bafb"
    },
    "metrics": {
     "code_lines": 5437,
     "comment_lines": 312,
     "comment_to_code": "312/5437",
     "longest_comment_block": {
      "end": 5201,
      "lines": 19,
      "start": 5183
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_falsifiable_card_contract.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "55d32db2eaaad1c7e2966ea71e6a8eee1c46843d",
     "bytes": 25430,
     "sha256": "dce53aa73dba7622781110a42c714077de9823775e84d5994e76ea3430a87e3c"
    },
    "metrics": {
     "code_lines": 485,
     "comment_lines": 18,
     "comment_to_code": "18/485",
     "longest_comment_block": {
      "end": 216,
      "lines": 6,
      "start": 211
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_full_measurements_contract.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "1b4f9be245fdd8b99e5287790736724e5f4fd0ae",
     "bytes": 65261,
     "sha256": "90f873ce3f319079076f71979b2e46487cd4e279eeaeede78b10a7157f4a7540"
    },
    "metrics": {
     "code_lines": 1491,
     "comment_lines": 11,
     "comment_to_code": "11/1491",
     "longest_comment_block": {
      "end": 920,
      "lines": 2,
      "start": 919
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_inner_redispatch.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "6c9c73a5ff929e33e0c8cd2f3c18dc942c504fb7",
     "bytes": 142026,
     "sha256": "2378321a276e885ffc72761fbea2f2a52eba05ed226cfab70aa1c8ff220f9534"
    },
    "metrics": {
     "code_lines": 3142,
     "comment_lines": 67,
     "comment_to_code": "67/3142",
     "longest_comment_block": {
      "end": 252,
      "lines": 7,
      "start": 246
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_launch_preconditions.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "1b58abfa004ebdc77f85641c6ec6cc57e4b01cab",
     "bytes": 16394,
     "sha256": "be4e26b60a47835237b80998ebb331abf242cb8762a369eaac42a336429dac89"
    },
    "metrics": {
     "code_lines": 381,
     "comment_lines": 1,
     "comment_to_code": "1/381",
     "longest_comment_block": {
      "end": 63,
      "lines": 1,
      "start": 63
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_protected_codex_flow.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "78e19fee0dae223c0b6958fdce2de8d892686f36",
     "bytes": 103204,
     "sha256": "b8fedec265f486971ba42a2b3ce97f395c319629267d0d1550beed35540ad8e4"
    },
    "metrics": {
     "code_lines": 2324,
     "comment_lines": 52,
     "comment_to_code": "52/2324",
     "longest_comment_block": {
      "end": 1512,
      "lines": 4,
      "start": 1509
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_protected_runtime_record.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "9c8ba1c52472778a5f49ead9dbb8a4aff9ebfb59",
     "bytes": 63336,
     "sha256": "a3edf49c2acea6adf6d6b04f6f6895fe6217e6da06c1a42488f1cd62a102f723"
    },
    "metrics": {
     "code_lines": 1383,
     "comment_lines": 26,
     "comment_to_code": "26/1383",
     "longest_comment_block": {
      "end": 46,
      "lines": 5,
      "start": 42
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_review_cycle_change_brief_contract.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "c7c491858bc72a4ad9f9f858875c8baa73350776",
     "bytes": 632633,
     "sha256": "dd52d27ec116177cd41ea2188bc2d56a0ca6d7efcc745c69b5a76dfd2e5921a1"
    },
    "metrics": {
     "code_lines": 12096,
     "comment_lines": 966,
     "comment_to_code": "966/12096",
     "longest_comment_block": {
      "end": 3201,
      "lines": 54,
      "start": 3148
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_runtime_execution_contract.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "24d9434a9d853f83020296b8004fced6509af734",
     "bytes": 496440,
     "sha256": "bce25e488a9b1a9a817f48ae1c0c9f9100b0d12ee7b575b093742a9fddacfebb"
    },
    "metrics": {
     "code_lines": 9827,
     "comment_lines": 355,
     "comment_to_code": "355/9827",
     "longest_comment_block": {
      "end": 4268,
      "lines": 13,
      "start": 4256
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_skill_behaviour.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "4430ff5646b6ba7cf10b66597a44049c44e9aefd",
     "bytes": 96049,
     "sha256": "e521f339d43c4eb1d69b82f6cfd96c6c2b360a9af2f79e867f749d7ee10f51bd"
    },
    "metrics": {
     "code_lines": 2017,
     "comment_lines": 45,
     "comment_to_code": "45/2017",
     "longest_comment_block": {
      "end": 904,
      "lines": 3,
      "start": 902
     },
     "parser": "python-tokenize"
    },
    "path": "tests/test_terminal_owner.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "c748aa24c0f0c8c4024c94e095027c8e33c08dd9",
     "bytes": 120183,
     "sha256": "7d4468214488f3000dff39f654788ee60a5a46af89fbc10979253cfb404cdcf5"
    },
    "metrics": {
     "code_lines": 2665,
     "comment_lines": 84,
     "comment_to_code": "84/2665",
     "longest_comment_block": {
      "end": 730,
      "lines": 12,
      "start": 719
     },
     "parser": "python-tokenize"
    },
    "path": "tools/launch_preconditions.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "c448b144477c5ed3808ccd978067eca64d58ce08",
     "bytes": 16342,
     "sha256": "7bbdc83ac9ac87ab3058e9d3a2782ddd0c0ef92ee22e33622c51a4c6e0c2cc62"
    },
    "metrics": {
     "code_lines": 356,
     "comment_lines": 5,
     "comment_to_code": "5/356",
     "longest_comment_block": {
      "end": 251,
      "lines": 2,
      "start": 250
     },
     "parser": "python-tokenize"
    },
    "path": "tools/protected_codex.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "0665abd40f384043e66753fc6ac65ad2e2ab13e9",
     "bytes": 91156,
     "sha256": "1b5dd6811f3f91734c39ea2fedd6631f4a98f845b01f83d4654faabd61faa34b"
    },
    "metrics": {
     "code_lines": 2106,
     "comment_lines": 22,
     "comment_to_code": "22/2106",
     "longest_comment_block": {
      "end": 563,
      "lines": 4,
      "start": 560
     },
     "parser": "python-tokenize"
    },
    "path": "tools/protected_runtime_record.py",
    "status": "M"
   },
   {
    "head": {
     "blob_oid": "135caa9c9eeb8a29fd8169af2e138322e4c4da14",
     "bytes": 72637,
     "sha256": "17e8ece13f95b12cf7cc344add21fc7e2890b6b0b7912e30a227e99ede298329"
    },
    "metrics": {
     "code_lines": 1683,
     "comment_lines": 31,
     "comment_to_code": "31/1683",
     "longest_comment_block": {
      "end": 56,
      "lines": 6,
      "start": 51
     },
     "parser": "python-tokenize"
    },
    "path": "tools/terminal_owner.py",
    "status": "M"
   }
  ],
  "head": "80acfe967441fc5e4634ba550cf03c1a9a29d5c5",
  "repository_distribution": {
   "longest_comment_block": {
    "count": 151,
    "max": 142,
    "median": "4/1",
    "p90": 19
   },
   "ratio": {
    "count": 151,
    "max": "170/161",
    "median": "26/1383",
    "p90": "44/481"
   }
  },
  "schema": "review-diff-measurement-v1"
 },
 "schema": "review-evidence-v1"
}
```

## Pattern Deviations

| # | CLAUDE.md Section | Documented Convention | Actual Code | File:Line |
|---|-------------------|----------------------|-------------|-----------|
| 1 | Quality gates | The published local block is the permanent release gate | Five consecutive commits of the release fail `tests.test_version_consistency` (LCR-25) | `hooks/pre-commit:102` |
| 2 | Conventions (new bullet) | Current launch checks apply the judgment floor | `produce_record` mints a below-floor Claude verifier record; planning/synthesis/gate owners are unchecked (LCR-03) | `tools/protected_runtime_record.py:2138` |

## Summary

The routing intent is implemented correctly for the launches the code actually resolves, and the whole published gate is green. It should not be relied on as shipped: one regression blocks every Claude protected verifier for promoted packages with a high judged card (LCR-01), the preflight CLI now crashes on the inventory shape its own documentation showed until this release (LCR-02), the floor is enforced only on a self-declared inventory while the CHANGELOG claims more (LCR-03), and a byte trim quietly moved competing-interpretation authority from the operator to a model (LCR-05).

❌ **Needs fixes** — 25 findings: 1 critical, 6 medium, 18 low.

## Handoff

- Source: `operator request — review what Codex changed in version 15.4.0 (c80cca54^..80acfe96)`
- Scope: `LCR-01`, `LCR-02`, `LCR-03`, `LCR-04`, `LCR-05`, `LCR-06`, `LCR-07`, `LCR-08`, `LCR-09`, `LCR-10`, `LCR-11`, `LCR-12`, `LCR-13`, `LCR-14`, `LCR-15`, `LCR-16`, `LCR-17`, `LCR-18`, `LCR-19`, `LCR-20`, `LCR-21`, `LCR-22`, `LCR-23`, `LCR-24`, `LCR-25`
- State: `reviewed`
- Evidence: `80acfe967441fc5e4634ba550cf03c1a9a29d5c5`; nine-lens review plus 26 adversarial verifications; published gate 4640 tests, 0 failed
- Next: `/impl-guide docs/audits/latest-changes-review-20261004-0902.md medium`
