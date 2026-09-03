*plumbrule v12.0.1*

# Operator findings — a delegated runtime's returned values are consumed as measurement with nothing requiring a re-measure

**Generated:** 2026-09-03 21:54:25 CEST
**Toolkit version:** 12.0.1
**Source:** operator request to exercise the delegation route immediately after the `-1818` verification ("możemy to od razu sprawdzić"); a live read-only `codex exec` probe run by the orchestrator at HEAD `6a983f9`, recorded in full at `~/claude-evidence/merged-review-v5-round2-cards/CODEX-DELEGATION-PROBE.md`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

`IMPL-15` bound the **launch coordinates** of a delegated card to its record —
`references/runtime-execution.md:725-730` requires "the model and effort **that record actually
carries**, never the pair the plan requested". That rule is correct, landed, and `verified`. It
covers the rung. It says nothing about the *substance* a delegated runtime returns, and this finding
is about that.

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | high | `references/runtime-execution.md` `## Delegated execution` and the delegated-card evidence rule at `:725-730` | **A delegated runtime's returned values are admitted as measurement, and no tracked instruction requires the orchestrator to re-measure any of them, so a silently wrong value reaches an artifact.** Measured live on 2026-09-03 at HEAD `6a983f9` with `codex exec --cd <repo> -s read-only` (`model: gpt-5.6-luna`, `reasoning effort: xhigh`, session `01a068cd-00d6-7283-8cda-a56b88437f1f`), asking for three read-only facts. Two returned correct (`TESTFUNCS=240`, `SKILLS=30`); the third returned `VERSION=1.0.1` against a true `12.0.1`. The failure is not the tool, the sandbox, git, or the data on disk: the agent's **own first command already printed `VERSION=12.0.1`**, and it then ran `od -An -tx1 -c version.txt`, whose hex row `31 32 2e 30 2e 31` is unambiguous, misread the space-separated `-c` character row as `1.0.1`, wrote "`version.txt` contains `1.0.1`", and **reported that in place of its own earlier correct value**. Exit status was `0`, output was well-formed in exactly the requested shape, and nothing in the response distinguished the wrong field from the right ones. Measured over the tracked corpus, the number of skills or references requiring a delegated card's returned values to be independently re-measured is **0**. Outcome: the delegated-card contract states that a delegated runtime's returned values are a claim set, never evidence, and names the orchestrator's independent re-measurement as the admissible reading — the same standing `impl-verify` already gives an implementation report ("Treat the implementation report as a claim set to re-measure, not current evidence"). |

## Expected effects

The command below is pipe-free by construction. A `|` inside a Markdown table cell must be escaped
as `\|`, and Python then reads that as a literal pipe rather than regex alternation, so an escaped
alternation silently matches nothing and the reading returns a false zero. It was run as written
before this report was committed and returned the recorded value.

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260903-2154-delegated-values-are-trusted.md#OP-01` | how many tracked skills or references require a delegated card's returned values to be independently re-measured | `python3 -c "import pathlib,re;ps=list(pathlib.Path('.').glob('*/SKILL.md'))+list(pathlib.Path('references').glob('*.md'));f=lambda t,p:len(re.findall(p,t,re.I));print({'files_requiring_independent_remeasure_of_delegated_values':sum(1 for p in ps if f(p.read_text(encoding='utf-8'),r'delegated[^.]{0,140}re-?measure')+f(p.read_text(encoding='utf-8'),r're-?measure[^.]{0,140}delegated'))})"` — run from the repository root | `{'files_requiring_independent_remeasure_of_delegated_values': 0}` |

## Handoff
- Source: `operator request, 2026-09-03`; live probe evidence at `~/claude-evidence/merged-review-v5-round2-cards/CODEX-DELEGATION-PROBE.md`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `6a983f99916eb9b8ab1c15bd84882678f324f7d2`. The reading re-run at that commit returns the recorded value. The probe's own transcript carries the contradiction in one place: the 26,104 ms result block prints `VERSION=12.0.1` and the final answer prints `VERSION=1.0.1`.
- **What is deliberately NOT duplicated here.** The delegated sandbox hazard already has an identity: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-07`, which prescribes pinning an explicit `--sandbox` value into both the delegated-launch contract and the allowlist entry. This probe supplies two corrections to that card and mints no second identity for it: (a) `approval: never` and `sandbox: danger-full-access` are **not CLI defaults** as the round recorded — they are set in the operator's own `~/.codex/config.toml`, so a fix that only refuses `--dangerously-bypass-approvals-and-sandbox` changes nothing; (b) passing `-s read-only` on the invocation **does** override that config, proven in this run's transcript by `zsh:1: operation not permitted: ps` and `tee: /dev/stderr: Operation not permitted`. Likewise the empty delegation cost baseline already has `#IV-10` and `#IV-20`; this probe supplies its first real numbers — **118 s wall clock and 35,133 tokens** for three one-line read-only facts, of which roughly 90 s went to an unrelated investigation of `git`/`xcodebuild` cache warnings after the answer was already in hand.
- Next: `/impl-guide docs/audits/operator-findings-20260903-2154-delegated-values-are-trusted.md low`
