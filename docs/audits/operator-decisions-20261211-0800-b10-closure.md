# Operator decisions — Package B-10 closure after the IMPL-1 stall

**Generated:** 2026-12-11 08:00:00
**Source:** `docs/impl-guides/review-cycle-delivery-20261210-1825-ledger-20261211-0428.md` (commit `83ac3b99`), the B-10 cycle's terminal ledger (BLOCKED: stall after four rounds).
- Mateusz, 2026-12-11, in session, answering the guide-me walkthrough of that terminal ledger: "D1-A", "D2-B", "D3-A", "D4-B", "D5-A".

**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-b10`, branch `claude/b10-performance-bundling-and-ergonomics-20261210`, head `83ac3b99b9b67352869d767a2dd3425c7e261c0c`

## Context

The cycle verified IMPL-2..IMPL-8. IMPL-1, the sole card planning OP-01, was verified `partial` four times: every reading the guide set prints its target and every listed defect was repaired, but each `exhaust-all-defects` pass found further lexical-detector shapes across seven languages. The stall terminator then refused another attempt. Every reading below was re-run at `83ac3b99` with `tools/plumbrule-env`; each `landed` delivery commit was proven by its reading at `<commit>^` and `<commit>`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-452 | How does IMPL-1 (OP-01) end after the stall? | D1-A: close as-is; the remaining detector shapes are accepted limits of a heuristic candidate list | The `discharged` row for OP-01 and the four `landed` rows for IV-03..IV-06 below | Mateusz (in session, 2026-12-11) | approved |
| G-453 | IV-02: fix the `TypeError` an unhashable-key literal raises in `tools/report_preflight.py`? | D2-B: reject | The `rejected` row for IV-02 below | Mateusz (in session, 2026-12-11) | approved |
| G-454 | Keep IMPL-7's timeout output without the earlier gates' green summaries (integration repair `4441795d`)? | D3-A: accept | No change; failure bytes and JSON receipt fields stay intact | Mateusz (in session, 2026-12-11) | approved |
| G-455 | Merge and release the branch? | D4-B: merge and release once G-452 and G-453 are committed | Full publish as the operator defines it (bump, gate, fast-forward `main`, tag, push, GitHub Release); `./install.sh` only when named | Mateusz (in session, 2026-12-11) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics.md#OP-01` | discharged | Mateusz (G-452) | The `perf_hotspots` section landed and OP-01's reading prints its target `True True True` at `83ac3b99` (value at emission `False False True`); all 15 IMPL-1 readings print their targets in `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261211-0419.md`. The card stays `partial` only on further lexical shapes its prose requires; the operator accepted them as limits of a heuristic candidate list and declined another round. | a review acts on a `perf_hotspots` row that is wrong for one of the shapes listed in the 20261211-0419 verification | `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825.md#IMPL-1` cannot converge |

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261210-2300.md#IV-03` | landed | Mateusz (G-452) | landed (G-452): the `while` condition offset is no longer an unnamed integer literal | an unnamed multi-character offset returns to `tools/review_perf_facts.py` | `810803384c9a2ae1a8d6c193600d410dcb058132` | `python3 -c "import ast;f='tools/review_perf_facts.py';[print(f'{f}:{n.lineno}') for n in ast.walk(ast.parse(open(f,encoding='utf-8').read())) if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add) and isinstance(n.right,ast.Constant) and type(n.right.value) is int and n.right.value>1]"` — from the toolkit root | prints nothing at `83ac3b99` and at the delivery commit; prints `tools/review_perf_facts.py:271` at its parent |
| `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261210-2300.md#IV-04` | landed | Mateusz (G-452) | landed (G-452): the iterable-exclusion assertion now fails when a `for` loop's iterable is measured as its body | the iterable-exclusion assertion passes under that mutation again | `810803384c9a2ae1a8d6c193600d410dcb058132` | Manual observation — replace `test = [loop.test] if isinstance(loop, ast.While) else []` with `test = [loop.test] if isinstance(loop, ast.While) else [loop.iter]` in `tools/review_perf_facts.py`, run `python3 -m unittest tests.test_review_facts.PerfHotspotsTests.test_python_comprehensions_iterables_and_passed_calls_are_not_loop_io`, restore | `FAILED (failures=1)` at `83ac3b99` and at the delivery commit; `OK` at its parent |
| `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261211-0125.md#IV-05` | landed | Mateusz (G-452) | landed (G-452): both halves of integration repair `e857080f` are pinned by `tests.test_review_facts` | either half of `e857080f` can be reverted with `tests.test_review_facts` green | `7904c78a2c885eba67298ebba08253341e2a1c54` | Manual observation — in `tools/review_perf_facts.py`, (a) replace `_params`' `if call:` and its `return _split(...)` line with `if call and ext == ".swift":` and `text = re.sub(r"\b\w+\s*:\s*", "", text)`, (b) separately replace `_marker`'s `if word == "await" else ""` with `if word[-1].isalnum() else ""`; run `python3 -m unittest tests.test_review_facts` after each, restore | `FAILED (failures=1)` under each change at `83ac3b99` and at the delivery commit; `OK` under each at its parent |
| `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261211-0125.md#IV-06` | landed | Mateusz (G-452) | landed (G-452): a one-line generated Dart list no longer drives the signature scan super-linear | the time ratio for the doubled Dart line exceeds 2.5 again | `7904c78a2c885eba67298ebba08253341e2a1c54` | `python3 -c "import sys,time;sys.path.insert(0,'.');from tools.review_perf_facts import perf_hotspots as P;L=lambda n:{'lib/gen/bytes.dart':'const List<int> kBytes = ['+', '.join('0x%02x'%(i%256) for i in range(n))+'];'+chr(10)};T=lambda n:(lambda s:(P(L(n)),time.perf_counter()-s)[1])(time.perf_counter());a=T(10000);b=T(20000);print(round(a,1),round(b,1),round(b/a,1))"` — from the toolkit root | `0.0 0.0 1.7` at `83ac3b99`; `0.0 0.0 1.8` at the delivery commit; `11.5 48.0 4.2` at its parent |

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261210-2300.md#IV-02` | rejected | Mateusz (G-453) | synthetic reach only: the crash needs a hand-written negative control or value that is a literal with an unhashable key, which no report in this repository carries | a real report's negative control or value is a literal with an unhashable key |

## Handoff
- Source: `docs/impl-guides/review-cycle-delivery-20261210-1825-ledger-20261211-0428.md`
- Scope: `docs/audits/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics.md#OP-01`, `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261210-2300.md#IV-02`, `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261210-2300.md#IV-03`, `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261210-2300.md#IV-04`, `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261211-0125.md#IV-05`, `docs/impl-guides/operator-findings-20261210-1805-b10-performance-bundling-and-ergonomics-impl-guide-20261210-1825-verify-report-20261211-0125.md#IV-06`
- State: `reviewed`
- Evidence: `83ac3b99b9b67352869d767a2dd3425c7e261c0c`
- Next: release 16.12.85 under G-455
