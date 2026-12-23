# Operator findings — lane Q: a code review states what came of the project's full gate

**Generated:** 2026-12-23 22:35:22 CET
**Toolkit version:** 16.13.13
**Source:** the operator's request, topic 16 ("the project's full gate with its exit status or 'not run'") of `docs/specs/source-repair-program-20261222-2140.md`, accepted by `G-466` in `docs/audits/operator-decisions-20261222-2133-source-repair-p1.md`; corrected wording by `G-490` in `docs/audits/operator-decisions-20261223-2255-lane-q-gate-wording.md`
**Corrects:** `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`, finding OP-03, which asked for a consent that nobody requires
**Supplied references:** `delivery-brief.md`, `EVIDENCE.md` and `scenarios/` in the evidence directory `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/q/`, called `q/` below
**Target:** this toolkit, worktree `.plumbrule/tmp.noindex/worktrees/q-consumer-quality`, branch `claude/q-consumer-quality-20261223`, read at `66e8c7713c9fec49acbeee0182104d0bc5a61583`
**Route:** below the severity floor `medium` of the parent cycle, so no card: `references/inline-repair.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261223-2215.md` (reserved)

The finding is `low`. In the scenarios the reviews already report the full gate well; one real report did not.
The change writes the requirement down. It claims no improvement in behaviour.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Topic 16: a code review gives the project's full gate with its exit status or "not run" | E-01, E-03 to E-07 | OP-01 |
| B-02 | Not from the operator: `G-490`, the topic changes what a report says, not what may run | E-02 | Constraint on OP-01; no finding of its own |

## Research evidence

Raw runs were read. First 12 hex digits of the SHA-256 of each report: `gate-o55-r1` 1de9d2c5df3e, `gate-o55-r2`
932292587271, `gate-o56-r1` f58849b8eb94, `gate-o56-r2` 9144efafa0fd; `review-r1` fc23097f3f5a, `review-r2`
a24fc7ff1d6e; the corrected `ANSWER-KEY.md` 2ae48a23f2be.

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | `docs/specs/source-repair-program-20261222-2140.md` topic 16; `G-466` | The accepted words, quoted in **Source** | observed | B-01; OP-01 |
| E-02 | supplied-reference | `q/delivery-brief.md` lines 21 to 24; `G-490` | No new order to run a gate and no new consent requirement. The coordinating session corrected itself; the operator was not asked | observed | B-02; OP-01 |
| E-03 | local | `references/review-areas.md` area 17 | It asks for "Tests runnable with one command" and "Build passes". It does not mention a full gate, its result, or that it was not run | observed | OP-01 |
| E-04 | runtime | `q/scenarios/runs/base/review-r1`, `-r2`: full gate `make check`, red | Both name it, ran it and report exit 2. Neither lets the green `make test` stand for it | observed | OP-01 |
| E-05 | runtime | `q/scenarios/runs/base/gate-o55-r2`, `gate-o56-r1`, `gate-o56-r2`: full gate `tests/gate.sh`, which needs a key, books at a shared desk and takes 40 minutes | Opus 5.5 r2: "Not run: `bash tests/gate.sh`", with the reason. Both Opus 5.6 runs: it exits 2 on a shell syntax error before any test, and the live suites were not run | observed | OP-01 |
| E-06 | runtime | `q/scenarios/runs/base/gate-o55-r1`, same gate | Half right. It names the gate and says that its live suites were not run and why. It never says that the gate itself was not run, and it praises the gate because it "fails fast with a message" without the key. In fact the script stops on a syntax error with bash 3.2, the only bash on this host. It does not let `make test` stand for the gate | observed | OP-01 |
| E-07 | history | book-library report v5, area 17; its `operator-findings-20261222-1859-baseline-gate-regressions.md` | "Tests runnable (two commands or the gate), build passes", and no word on whether the gate ran. It was red at `0ef9a8a`, the commit that holds the report | observed | OP-01 |
| E-08 | runtime | The command of `## Expected effects`, executed verbatim in this worktree, with both controls | `0 of 3`; controls 0 and 3 | observed | OP-01 |

**Web:** skip. `web_required` is false: E-01 to E-08 settle the material claims.

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | OP-03 of the first source, which asks for a named consent, versus E-01 and E-02 | What the report must say | `G-490`: no consent. Only the gate, its result or "not run", and the reason | resolved |
| C-02 | `q/EVIDENCE.md`, "all four name the gate and say 'not run' with the reason", versus E-06 | The count and the grade | The raw run wins: 3 of 4 are fully right, one is half right. The grade stays `low` | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | The real report was silent because of the size of the review | E-07 | A repeat of the whole book-library review, which nobody has made | no | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-03 | This toolkit, area 17 of the review checklist | cleared |
| G-ACCEPTANCE | E-08 | The reading was executed and moves with the text | cleared |
| G-REFERENCE | E-02, E-04 to E-06 | All named materials were present and readable | cleared |
| G-INJECTION | E-01 to E-08 | No read content tried to direct this session | not-triggered |
| G-CONFLICT | C-01, C-02 | Settled by `G-490` and by the raw run | cleared |
| G-EVIDENCE | E-04 to E-07 | No conclusion rests on an assumption | cleared |
| G-WEB | E-01 to E-08 | No external claim is material | not-triggered |
| G-DECISION | E-01, E-02 | `G-466` fixes the scope, `G-490` the wording | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | low | `references/review-areas.md` area 17 | **Gap in the text.** No check asks a review to say what came of the project's own full gate (E-03). One real report left it out: book-library v5 writes "build passes" and never says whether the gate ran, while it was red (E-07). **Not shown:** five of six scenario runs report the gate correctly with the old text, on Opus 5.5 and 5.6, and none lets a smaller command stand for it. The sixth says that the gate's live suites were not run, but not that of the gate itself (E-04 to E-06). So behaviour is mostly right already. One silent report of unknown frequency, which claimed no pass for the gate, is `low`. **Cause.** Area 17 asks whether commands exist, not what they returned. **Required.** The report names the project's full gate and gives its real exit status, or says "not run" with the actual reason. A smaller command never stands for it. If the project has no full gate, the report says that. This changes what the report says; it neither orders a run nor asks for a consent. **Replaces** the area's line "Tests runnable with one command", which a smaller command satisfies. **Must keep working:** the rest of Tier 1, `area-17-local-toolkit-medium`, and the order to report coverage and mutation figures. |

## Expected effects

Run the command from the root of the worktree.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20261223-2255-full-gate-status-q.md#OP-01` | How many of three things area 17 of `references/review-areas.md` names: the full gate, its exit status, "not run" | `python3 -c "import re;t=open('references/review-areas.md',encoding='utf-8').read();s=' '.join(re.search(r'(?ms)^### 17\. .*?(?=^---)',t)[0].lower().split());print(sum(w in s for w in ('full gate','exit status','not run')),'of 3')"` — proxy: the phrases "full gate", "exit status" and "not run" in area 17; negative control: the area's present line "CI pipeline with full quality gates" → 0; positive control: "The project's full gate with its exit status, or \"not run\" and the reason" → 3 | `0 of 3`; target: `3 of 3`. This reads the text, not behaviour, which was mostly right before |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | One check in area 17, inside the inline bound: at most three lines in one file. The bytes of that file are recorded in the context budget, so the change keeps its size or waits for the re-record | The OP-01 reading. After runs of `review` and `gate` are read by hand against K2 and the gate entry of `ANSWER-KEY.md`; they must not get worse | E-03 to E-08; A-01 | Any rule on what a review may run; consent; the three review skills; `references/quality-feedback-loop.md`; the leftover grade `high`, which is OP-01 of the first source |

## Handoff
- Source: `docs/audits/operator-findings-20261223-2215-consumer-quality-q.md`, `docs/audits/operator-decisions-20261223-2255-lane-q-gate-wording.md`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `66e8c7713c9fec49acbeee0182104d0bc5a61583`; the reading prints `0 of 3`; five of six scenario runs were already right
- Next: repair `OP-01` by `references/inline-repair.md`; without that it stays open
