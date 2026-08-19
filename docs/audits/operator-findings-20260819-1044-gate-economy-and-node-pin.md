# Operator findings — gate economy, and a mitigation that does not exist

**Generated:** 2026-08-19 10:44:00
**Source:** operator instruction of 2026-08-19 — "mieliśmy usunąć zduplikowane czynności" — measured
against this session's own gate logs and against `tests/node_runtime.py`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`

## Why these three

The first two are economy findings the operator asked for by name, and they are recorded with the
measurement that produced them rather than as an impression. This session's own logs carry **56 full
Python-suite runs totalling 677 minutes — 11.3 hours — at a mean of 726 s.** A large share of those
were the *second* run of a pair whose only difference was one added Markdown file.

The third was found while measuring the second and is not an economy finding at all: a documented
safety net that has not existed for twelve days.

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | ⚠️ med. | Economy / delivery procedure | `start-impl` and `impl-verify` both instruct the author to stage the report and **re-run the full test suite**. The delta between that run and the integration run that precedes it is exactly one file under `docs/`, and only the modules that read `tracked_markdown_records()` can see it — five of them. Measured on this round's own artifacts: the derived subject set is **597 tests in 291 s** against **1130 tests in 726 s** for the whole suite, at identical verdicts. Across this cycle's rounds the rule cost roughly 70 minutes of wall clock that measured nothing the integration run had not already measured. The rule is right that the staged state is the measurement state; it is wrong that the whole suite is the measurement. |
| OP-02 | 💡 low | Economy / test runtime | `tests/test_finding_guard.py` runs **225 tests in 158.8 s — 22% of a 726 s suite in one module**, at 0.71 s/test against a suite mean of 0.64 s. Every full-suite run in this repository pays it, and this session paid it 56 times. No profile exists, so it is not known whether the cost is fixture construction, subprocess launches, or a small number of outliers. |
| OP-03 | ⚠️ med. | Correctness / host preconditions | `tests/node_runtime.py` skips rather than fails when `node` is not major 22, and its own docstring states the mitigation: *"The CI pin this card also adds is what keeps the skip from being silent."* **CI has created no job since 2026-08-07** — five consecutive runs conclude `failure` in the same second with `total_count: 0`. The documented mitigation for a silent skip has therefore not existed for twelve days, which is why a suite reporting a lower count on ambient Node 26 still printed `OK` and looked green. The sound shape is narrower than a test-count floor: **fail** when `node` is present with the wrong major — the operator meant to run it — and **skip** only when `node` is absent, the legitimate off-platform case the current behaviour was written for. That makes the guard independent of a CI that is not running. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-01` | both delivery skills mandate a full-suite re-run for a staged report | `python3 -c "$(printf '%s\n' 'import pathlib' 'for s in ("start-impl","impl-verify"):' '    t=pathlib.Path(s+"/SKILL.md").read_text(encoding="utf-8")' '    print(s, "mandates the full suite when staging:", "run the full test suite once, with it staged" in t)')"` | `start-impl mandates the full suite when staging: True` / `impl-verify mandates the full suite when staging: True` |
| `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-02` | the guard module's share of suite runtime | `bash -c 'python3 -m unittest tests.test_finding_guard > /dev/null 2>/tmp/fg.err; grep -oE "Ran [0-9]+ tests in [0-9.]+s" /tmp/fg.err'` | `Ran 225 tests in 158.810s` |
| `docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md#OP-03` | a wrong-major `node` is skipped rather than failed, and the docstring names CI as the mitigation | `python3 -c "$(printf '%s\n' 'import pathlib' 't=pathlib.Path("tests/node_runtime.py").read_text(encoding="utf-8")' 'print("skips on the wrong major:", "NODE_RUNTIME_WRONG_MAJOR" in t and "SkipTest" in t)' 'print("names the CI pin as the mitigation:", "CI pin" in t)')"` | `skips on the wrong major: True` / `names the CI pin as the mitigation: True` |

## Handoff
- Source: `operator instruction of 2026-08-19`, measured against this session's gate logs, `tests/test_finding_guard.py`, and `tests/node_runtime.py`
- Scope: `OP-01`, `OP-02`, `OP-03`
- State: `reviewed`
- Evidence: `e384732`; 56 full-suite runs totalling 677 min in this session's logs; the derived subject set measured at 597 tests / 291 s against 1130 / 726 s; `tests/test_finding_guard.py` at 225 tests / 158.8 s; five CI runs concluding `failure` in the same second with zero jobs
- Next: `/impl-guide docs/audits/operator-findings-20260819-1044-gate-economy-and-node-pin.md medium`

## Boundary

`OP-01` must not weaken the staged-state rule itself — the staged state remains the measurement
state, and the unstage-and-re-run path on a red run stays. What changes is which gates run, and it
must be **derived** (`grep -l tracked_markdown_records tests/*.py`) rather than listed, or the next
module to read tracked markdown will be silently outside it.

Both delivery skills are byte-tight: `start-impl/SKILL.md` has **5 B** of payload headroom and
`impl-verify/SKILL.md` has **72 B**. The replacement must be net-neutral or shrinking in each. This
cycle has taken the trim rather than a ceiling three times; take it a fourth.
