*plumbrule v12.0.1*

# Operator findings — the staged-role gate runs whole test modules to check one staged file

**Generated:** 2026-09-03 14:05:17 CEST
**Toolkit version:** 12.0.1
**Source:** operator observation that adding one implementation guide or report costs tens of minutes of gate, when the only new fact is one file's format
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

This supersedes the fix proposed in `docs/audits/operator-findings-20260903-1318-report-sweep-cost.md`
as an answer to the operator's actual complaint. That finding's memoisation is real and worth
landing, but it removes about 111 s of roughly 360 s and reduces no tests; the wait remains.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` against a single staged artifact | **The staged-role gate validates one staged file by running entire test modules, so the cost of adding an artifact is the cost of the whole contract suite rather than the cost of parsing that artifact.** Measured: the dispatcher's `REPORT_READER` entry is `(python3, -m, unittest, tests.test_report_content_contract)` — the whole module — and the sibling entries for the goal, lightweight and review-cycle readers have the same shape. That module holds **235** tests. Classified by what they read: **73** sweep the 229-report corpus, **45** are reader-mutation or pre-rule-floor controls, and **151** are per-artifact parsing checks. Only the last class can say anything about a newly staged file; the other two answer "is the reader still honest", which is a property of the reader and not of the artifact being staged. Adding one guide therefore pays for 229 reports being re-read and for every mutation control in the module, on every staged commit. Observed cost of that module alone in this round: 864 s, 1,508 s and 1,711 s in three separate runs. Outcome: the staged-role gate runs the per-artifact class against the staged paths, and the corpus sweeps and reader-mutation controls run where they belong — once per tree, in the whole-tree gate — so the price of adding an artifact is proportional to the artifact. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md#OP-01` | how many tests the staged-role gate runs for one staged report, split by what they read | `python3 -c "import re,pathlib;src=pathlib.Path('tests/test_report_content_contract.py').read_text();tests=re.findall(r'(?m)^    def (test_\w+)',src);bodies=re.split(r'(?m)^    def test_\w+',src)[1:];sweep={n for n,b in zip(tests,bodies) if 'corpus' in b};mut={n for n,b in zip(tests,bodies) if 'mutat' in b.lower() or 'load_bearing' in n or 'would_have_failed' in n};print({'total':len(tests),'corpus_sweeps':len(sweep),'reader_controls':len(mut),'per_artifact':len(tests)-len(sweep|mut)})"` — run from the repository root | `{'total': 235, 'corpus_sweeps': 73, 'reader_controls': 45, 'per_artifact': 151}` |

## Handoff
- Source: `operator observation`, measured here
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `dceef8734df10f67599ea6e6811557a993dc254d`. The reader re-run at that commit returns the recorded value. **What must not be lost:** the corpus sweeps and mutation controls are load-bearing — `IMPL-47` showed this round that removing one boundary reddens 41 subtests across 21 committed reports, and the pre-rule floors are what prove a reader has not been silently narrowed. They are not waste; they are simply in the wrong gate. Reading all 200 pre-boundary texts costs **0.002 s** once the corpus is derived, so their cost is not the sweep but the boundary derivation and their placement on the per-artifact path.
- Next: plan as a card. The split must be explicit and fail closed — a test that cannot be classified runs in BOTH gates rather than neither, and the staged-role gate keeps every check that reads the staged blob. The prize is the operator's actual complaint: adding one guide should cost seconds, not the whole contract suite.
