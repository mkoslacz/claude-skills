# Operator findings — Node runtime support policy

**Generated:** 2026-08-27 16:04:13 CEST
**Toolkit version:** 12.0.1
**Source:** operator request of 2026-08-27 — whether the toolkit should move to a current Node release, given that the documented gate repeatedly refuses the ordinary `node` on `PATH` and demands an older one
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Decide whether the toolkit should update Node to the newest release, given that the documented gate block keeps refusing the ordinary `node` on `PATH` and requires an older major. | `E-01`, `E-02`, `E-03`, `E-04`, `E-05`, `E-10`, `E-13`, `E-14` | `OP-01`, `OP-03` |
| B-02 | If the answer is yes, produce an operator-findings report and an implementation guide. | `E-01` | route selection, not a finding source — this report is the operator-findings half; the guide is its `Next` |
| B-03 | Implicit in B-01 and preserved separately because it is independently checkable: the stated precondition must be the real one, since the operator's question is about whether the constraint is still justified. | `E-06`, `E-07`, `E-08`, `E-09`, `E-15` | `OP-02` |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-27, the message beginning "okej a czy my nie powinniśmy aktualizować noda" | Asks whether to update Node to the newest because the gate keeps refusing the ordinary `node`; instructs that an operator report and an implementation guide follow if so. | observed | `B-01`, `B-02` |
| E-02 | runtime | `node --version` on the session `PATH`; `/usr/local/opt/node@22/bin/node --version` | Ambient major is `v26.0.0`; a `node@22` (`v22.22.3`) exists only under an explicit prefix. | observed | `B-01` |
| E-03 | local | `design-prototype/tools/quality/run-node-coverage.js:19`, `:149` | `REQUIRED_NODE_MAJOR = 22` compared with `===`, throwing `NODE_COVERAGE_RUNTIME_UNSUPPORTED` before any side effect. | observed | `OP-01` |
| E-04 | local | `tests/node_runtime.py:26`, `resolve_node_22` | The same equality gates **every Python-suite `node` shell-out**, not only native coverage. | observed | `OP-01` |
| E-05 | local | `design-prototype/tools/package.json` `engines.node` | Declares `>=22`, a floor, so `npm ci` accepts any major at or above 22. | observed | `OP-01` |
| E-06 | local | `CLAUDE.md:648-649`, mirrored into `AGENTS.md` and `README.md` | States the cause as "Node 26 changes the `node --test` reporter contract". | observed | `OP-02` |
| E-07 | local | `design-prototype/tools/quality/check-node-coverage.js:96`, `:108` | The parser already strips `ℹ` or `#` and its test-count regex accepts either prefix, so both reporters parse today. | observed | `OP-02` |
| E-08 | runtime | isolated fixture run under `v22.22.3` and `v26.0.0` | Node 22 emits TAP with `#`; Node 26 emits spec with `ℹ`; test files are omitted from Node 26's coverage table and the `all files` aggregate differs. Directory-grouped indented basenames and per-file figures were identical **on that fixture**. | observed | `OP-02` |
| E-09 | local | `check-node-coverage.js:135`, `:167` | The ratchet reads per-file floors keyed by trimmed basename plus `tests N`; it never reads the `all files` aggregate, and the inventory check derives from disk. | observed | `OP-02` |
| E-10 | web | `https://raw.githubusercontent.com/nodejs/Release/main/schedule.json`, accessed 2026-08-27 | v22 `maintenance` 2025-10-21, `end` 2027-04-30; v24 `lts` 2025-10-28, `maintenance` 2026-10-20; v26 `start` 2026-05-05, `lts` 2026-10-28. | observed | `OP-01`, `B-01` |
| E-11 | local | `.github/workflows/tests.yml:33`, `:95`; `design-prototype/templates/prototype-refresh.yml:55` | Three CI pins of `node-version: '22'`, one of them inside the template shipped into an operator's own prototype repository. | observed | `OP-01` |
| E-12 | local | `design-prototype/tools/test/quality/executable-quality.test.js:33`, `:775` | `NODE_COVERAGE_RUNTIME_SUPPORTED` is an `=== 22` equality, consumed as `skip:` rather than as a failure. | observed | `OP-03` |
| E-13 | runtime | `npm run test` under `v22.22.3` and under `v26.0.0`, this tree | Both exit 0 with `tests 359`, `fail 0`. Node 22 reports `skipped 5`; Node 26 reports `skipped 6`. The extra skip is the coverage-package test `E-12` gates. | observed | `OP-03` |
| E-14 | runtime | `node --experimental-test-coverage --test` under both majors, then this repository's own `parseCoverageReport`, `assertInventoryFloored` and `assertNodeCoverage` against the live baseline | The ratchet **passes** under `v26.0.0`: 359 tests, 31 measured files, zero floors below minimum. | observed | `OP-01` |
| E-15 | runtime | per-file comparison of the two coverage reports above against `quality/executable-quality-baseline.json` | Four source files' branch figures drift downward under Node 26 — `build-changelog.js` 80.2 → 79.41, `dump-dom.js` 65.25 → 64.79, `proto-comments.js` 78.94 → 78.69, `build-usecases.js` 62.38 → 62.09 — and 32 recorded floors sit at exactly zero margin, `build-changelog.js` landing precisely on its floor. | observed | `OP-02` |
| E-16 | local | `design-prototype/tools/README.md:84-86` | Records the cause as "later V8 versions can change branch counters without changing product behavior" — a different cause from `E-06`, and the one `E-15` confirms. | observed | `OP-02` |
| E-17 | local | `design-prototype/tools/README.md:130-131` | Records that the `render.js` floor came from a transcript measured on Node 25.8.2, not a Node 22 run — so the baseline already mixes majors. | observed | `OP-02` |
| E-18 | local | `tests/test_node_runtime_contract.py:213` | `test_required_major_matches_the_documented_precondition` asserts the constant equals 22, so the constant and its documentation move together. | observed | `OP-01` |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | `E-05` versus `E-03`/`E-04` | Whether an ordinary host can run the published gate block at all: a floor admits three majors, an equality admits one. | Not reconcilable as written; recorded as `OP-01` rather than resolved in research. | resolved |
| C-02 | `E-06` versus `E-07`/`E-08`/`E-15`/`E-16` | The recorded cause is what justifies the constraint. The mandatory-path copy names a mechanism that measurement refutes, while a non-mandatory file names the mechanism measurement confirms. | Measurement settles it: the reporter claim is false, the branch-counter claim is true. Recorded as `OP-02`. | resolved |
| C-03 | `E-15` versus `E-14` | Whether branch drift actually endangers the ratchet. | Both hold simultaneously: drift is real and the ratchet still passes, because no floor is currently above its Node 26 value. This bounds the change rather than blocking it — the coverage contract keeps an exact major, everything else does not. | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | This repository's real coverage ratchet passes unchanged under a non-22 major. | generalization from the isolated fixture in `E-08` | Run the real suite under Node 26 and evaluate the live baseline with the repository's own checker. | yes | confirmed by `E-14` |
| A-02 | V8 branch counters are stable across majors for this repository's code. | model prior, initially supported by the trivial fixture in `E-08` | Compare every per-file figure between majors. | yes | **refuted** by `E-15` — four files drift; the fixture was too simple to expose it |
| A-03 | Node 26 becomes Active LTS on 2026-10-28 and is Current until then, so pinning to it today pins to a Current line. | `E-10` | The published schedule is the primary source and was read directly. | yes | confirmed by `E-10` |
| A-04 | No consumer outside this repository depends on the exact `NODE_COVERAGE_RUNTIME_UNSUPPORTED` string. | evidence gap — the prototype template ships to operator repositories (`E-11`) | Grep an operator repository generated from the template. | no | non-material — the code is emitted by this repository, and the guide's cards do not change the error's name |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| `G-TARGET` | `E-01` names this repository, and the working directory resolves it exactly | target is unambiguous | not-triggered |
| `G-ACCEPTANCE` | each finding below carries a tree-side reader with a value measured now | every requested outcome is independently checkable | not-triggered |
| `G-REFERENCE` | `B-01` is a `direct-change`-shaped request that names no external material; `E-10` was fetched as a primary source anyway because the schedule is externally governed | no promised reference is missing | not-triggered |
| `G-INJECTION` | all content read is this repository's own source, plus one primary JSON schedule; none addresses the agent | nothing surfaced | not-triggered |
| `G-CONFLICT` | `C-01`, `C-02`, `C-03` | all three resolved by measurement, none needs an operator decision to state the findings | cleared |
| `G-EVIDENCE` | `A-01` confirmed by `E-14`; `A-02` refuted by `E-15`; `A-03` confirmed by `E-10` | no material conclusion rests on a model prior | cleared |
| `G-WEB` | `web_required` resolved to `use` because the support schedule is externally governed, unstable, and materially bounds the answer; `E-10` was retrieved | primary source obtained | cleared |
| `G-DECISION` | `E-14` plus `E-15` | The two candidate scopes are not equally supported. Widening everywhere is refuted by `E-15`; keeping the equality everywhere is refuted by `E-14` and `E-04`. Splitting the measurement contract from the runtime floor is the only scope both readings support. | cleared |

**Web:** `use` — `E-10`, triggered by `externally_governed` on the Node support schedule, which bounds whether "newest" is a defensible target.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | Runtime precondition | The Node major is enforced as an **equality** far outside the measurement that justifies it. `tests/node_runtime.py:26`'s `REQUIRED_NODE_MAJOR = 22` and `resolve_node_22` refuse a non-22 `node` for **every** Python-suite shell-out, and `run-node-coverage.js:149` compares with `===`, while `design-prototype/tools/package.json` declares `engines.node = ">=22"`, a floor. So `npm ci` succeeds on an ordinary host and the next command of the published block refuses it. The one measured reason for an exact major is branch-counter comparability in the native-coverage ratchet (`OP-02`), which no Python-side shell-out and no `npm run test`, `lint` or `format:check` invocation measures. Node 22 has been in maintenance since 2025-10-21 and ends 2027-04-30, while 24 is Active LTS to 2026-10-20 and 26 becomes Active LTS on 2026-10-28, so the equality currently excludes both LTS lines an operator would normally hold. Outcome: the runtime floor and the coverage measurement contract are separate constraints, the floor agrees with `engines`, and only the ratchet names one exact major. |
| OP-02 | medium | Contract accuracy | The precondition's cause is recorded two different ways, and the copy on the mandatory path is the false one. `CLAUDE.md:648-649` — mirrored byte-identically into `AGENTS.md` and `README.md` — states that "Node 26 changes the `node --test` reporter contract". Measured, that is not what bites: `check-node-coverage.js:96` already strips `ℹ` or `#` and `:108` accepts either prefix, so both reporters parse. `design-prototype/tools/README.md:84-86` records the real mechanism — later V8 versions change branch counters — and measurement confirms it: four source files drift downward between Node 22 and 26, and 32 recorded floors sit at exactly zero margin with `build-changelog.js` landing precisely on its floor. A wrong cause on the file every skill invocation reads is what let the constraint stand unexamined, and it points a reader at a mechanism that would survive any change to the real one. Outcome: the mandatory-path copies state the measured mechanism, and the tight-margin property that makes it matter is recorded where the ratchet is defined. |
| OP-03 | medium | Gate honesty | On any major other than 22 the Node gate **degrades silently instead of refusing**. `executable-quality.test.js:33` computes `NODE_COVERAGE_RUNTIME_SUPPORTED` as an `=== 22` equality and `:775` consumes it as `skip:`, so the nested full-suite coverage run is simply not performed. Measured like-for-like: `npm run test` exits 0 on both majors with `tests 359`, `fail 0`, but Node 22 reports `skipped 5` and Node 26 reports `skipped 6`. A contributor on an ordinary host therefore sees a green Node suite that never exercised the coverage path, and "green" means two different things depending on which `node` happened to be first on `PATH` — the same class of defect as a gate whose exit code is read from the wrong command. Outcome: an unsupported runtime is an explicit, named refusal or an explicitly reported non-measurement, never a silent skip inside an otherwise green run. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-01` | the majors the declared `engines` floor admits, against the majors the enforced constraint admits, over the candidate set 22/24/26 | `python3 -c "import json,re;eng=json.load(open('design-prototype/tools/package.json'))['engines']['node'];src=open('design-prototype/tools/quality/run-node-coverage.js',encoding='utf-8').read()+open('tests/node_runtime.py',encoding='utf-8').read();pin={int(m) for m in re.findall(r'REQUIRED_NODE_MAJOR[ :=]+(\d+)',src)};cand=[22,24,26];floor=int(re.search(r'>=[ ]*(\d+)',eng).group(1));print({'engines':eng,'engines_accepts':[c for c in cand if c>=floor],'gate_accepts':sorted(c for c in cand if c in pin)})"` | `{'engines': '>=22', 'engines_accepts': [22, 24, 26], 'gate_accepts': [22]}` |
| `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-02` | the mechanism the mandatory-path gate-block note gives as the reason for the Node precondition | `python3 -c "import re,subprocess as s;t=s.run(['git','grep','-h','-A2','-F','Node 22 is mandatory','--','CLAUDE.md'],capture_output=True,text=True).stdout;m=re.search(r'Node 26 changes ([^.]+)\.',' '.join(t.split()));print(m.group(1) if m else 'NOT-FOUND')"` | ``the `node --test` reporter contract; select `node@22` on PATH before either suite`` |
| `docs/audits/operator-findings-20260827-1604-node-runtime-support.md#OP-03` | the number of places in the Node suite where an unsupported runtime major is consumed as a `skip:` rather than as a refusal | `python3 -c "import re;t=open('design-prototype/tools/test/quality/executable-quality.test.js',encoding='utf-8').read();print(len(re.findall(r'skip:[^\n]*RUNTIME_SUPPORTED',t)))"` | `1` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | Split one conflated constraint in two: a **runtime floor** (`>=22`, agreeing with `engines`) for the Python suite's shell-outs, `npm run test`, `lint` and `format:check`; and a **coverage measurement contract** naming one exact major, which stays an equality. `tests/node_runtime.py` resolves against the floor, and its `resolve_node_22` name stops naming a version. `tests/test_node_runtime_contract.py:213` moves with the constant. | The `OP-01` reader returns matching `engines_accepts` and `gate_accepts` for the non-coverage path, and the documented block runs end to end on a host whose only `node` is 26. | `E-03`, `E-04`, `E-05`, `E-14`, `E-18`; `A-01` confirmed | Moving the ratchet's exact major from 22 to 24 or 26. That needs its own baseline re-measure and its own round; `E-15` is why it is not folded in here. |
| OP-02 | Replace the reporter-contract sentence in all three byte-identical gate-block copies with the measured mechanism, and record beside the ratchet that 32 floors sit at zero margin so the next reader knows why the exact major is not cosmetic. `.github/workflows/tests.yml` is the fourth copy and moves in the same commit. | The `OP-02` reader no longer returns the reporter claim; `test_every_documented_gate_block_copy_is_identical` and the CI-copy test stay green. | `E-06`, `E-07`, `E-15`, `E-16`, `E-17` | Rewriting `design-prototype/tools/README.md`'s existing correct account, or restating any coverage figure in prose — `E-17` records why a copied figure goes stale silently. |
| OP-03 | Make an unsupported runtime an explicit outcome: either a named refusal, or a skip that the run reports as a non-measurement rather than folding into a green summary. | The `OP-03` reader returns `0`, and a run on an unsupported major is distinguishable from a run on a supported one without counting skips by hand. | `E-12`, `E-13` | Changing the `NODE_COVERAGE_RUNTIME_UNSUPPORTED` error name, which operator repositories generated from the template may match on (`A-04`). |

## Handoff
- Source: `operator request` of 2026-08-27, preserved as `B-01`, `B-02`, `B-03`
- Scope: `OP-01, OP-02, OP-03`
- State: `reviewed`
- Evidence: `740b1e33` — 18 evidence rows, of which `E-13`, `E-14` and `E-15` are runtime measurements taken on this tree under both majors; `A-02` refuted by measurement rather than carried as an assumption; all eight material gates `cleared` or `not-triggered`
- Next: `/impl-guide docs/audits/operator-findings-20260827-1604-node-runtime-support.md medium`
