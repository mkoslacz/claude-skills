# plumbrule

A lightweight, Markdown-first toolkit for reviewing projects, turning findings into plans,
implementing them, and independently verifying the result.

The workflow keeps its state in ordinary versioned documents. A checker reading Markdown with an implementation of CommonMark
(`markdown-it-py`, a runtime dependency) derives
the finding graph in memory and rejects lost rows or broken links; no graph, ledger, sidecar, or
generated receipt is persisted.

## About this repository

My personal set of development skills for AI coding agents (Claude Code and Codex), MIT-licensed,
grown as I used it rather than designed in advance. Every skill is a Markdown procedure the agent
loads on demand; `tools/` and `references/` hold the Python checkers that keep the documents a
run writes consistent with each other.

Its main proving ground is the Szallas Group mobile app playground, `szallas-app-flutter`: it
started there as a training project, a Flutter reimplementation of the NOP app, then carried a
proof of concept for SPA and Litoralul, and became a playground for one master app covering NOP,
SPA and Litoralul. That repository's `docs/impl-guides/`, `docs/audits/` and `docs/cycle-state/`
are the lifecycle record these skills wrote there. This repository's own `docs/` is the same
record for the toolkit itself, which is developed with its own skills.

## Skills

One row per skill — which one to reach for, not just what order to run them in. The same
responsibility clauses live in [CLAUDE.md](CLAUDE.md)'s `## Skill map`; this table exists so a
newcomer does not have to open that file first.

| Group | Skill | Purpose |
|---|---|---|
| unassigned | `kickstart` | bootstrap a new/empty project with structure and conventions ready for review-driven development |
| unassigned | `learn-project` | deep-discover an existing project and configure Claude's memory/context around it |
| review | `extended-code-review` | full, multi-area code review of the whole project |
| review | `redo-code-review` | delta re-audit compared against the previous review |
| review | `latest-changes-review` | fast review of just the latest changes, not the whole project |
| review | `pragmatic-review` | subtractive review — whether code, guards, tests and documents deserve to exist at all |
| review | `tests-review` | the test suite as the subject — pyramid shape, flakiness, cost, host reproducibility, lanes |
| experience | `product-review` | capability and roadmap gaps |
| experience | `ux-review` | operability, recovery, accessibility, responsive behavior |
| experience | `conversion-review` | funnel and revenue mechanics |
| experience | `legal-review` | regulatory exposure and counsel handoff |
| memory | `vault-review` | Obsidian-vault quality and bot root causes |
| review | `merge-reviews` | presentation-only consolidation of explicit reports |
| review | `open-threads` | derived snapshot of work still open in text artifacts |
| delivery | `operator-brief` | turn a request into a reviewable specification, then promote it to one source report |
| delivery | `impl-guide` | turn a review report or findings into an implementation guide |
| delivery | `start-impl` | execute a guide — implement its cards |
| delivery | `impl-verify` | independently verify an implementation against its guide |
| delivery | `outcome-review` | verify that a closed finding's expected effect actually landed |
| delivery | `review-cycle` | orchestrate the bounded review-to-delivery cycle; explicit `plan-only` stops before implementation |
| delivery | `add-to-cycle` | admit, queue or refuse new scope for a running cycle, by a stated condition per outcome |
| delivery | `toolkit-repair` | route a toolkit defect from report to release in ten steps, and hand the consumer its resume commands |
| delivery | `progress-status` | one read-only table locating a guide: wave, rounds, cards done of total |
| unassigned | `toolkit-help` | answer questions about the toolkit itself — which skill fits, what a lifecycle word means |
| unassigned | `session-learnings` | measure one session's repeated work and write one evidence-only retrospective into the toolkit corpus |
| unassigned | `pr-export` | prepare a clean local PR branch from a private copy |
| delivery | `guide-me` | walk the operator through pending decisions and operator-side work, with consequences |
| delivery | `ingest-learnings` | derive learning decisions from Markdown and promote eligible entries into an ordinary source report |
| memory | `session-wrap-up` | end-of-session context preservation, memory routing, CLAUDE.md handoff |
| memory | `handover` | park unfinished work on a WIP branch and print the next session's prompt |
| memory | `brain-memory` | read from and write to the shared operational memory (Obsidian vault) |
| memory | `memory-curate` | index, deduplicate and reconcile the vault's `AI/` folder, by proposal only |

`design-prototype` moved to its own repository, `github.com/mkoslacz/design-prototype-skill`, on
2026-09-07 (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`) — its build
tooling, Node suite and `.fig` pipeline are no longer part of this one. The review skills are
Markdown procedures and load detailed area checklists only when those areas run.

## Workflow

```text
review report
    ↓ exact path + stable finding IDs
implementation guide
    ↓ exact guide path + IMPL IDs
implementation report
    ↓ result commit + tests + deviations
independent verification report
```

The complete shared rule is [references/review-lifecycle.md](references/review-lifecycle.md).
Its cost is one short `## Handoff` block per artifact plus a local check. Git history and exact
Markdown links are the audit trail.

For a running cycle, `tools/round_close.py resume` reads the committed guide, verification head
and live ledger. Its next action points to the launch admission or explains the stop.

- Reports are versioned and never overwritten.
- New lifecycle artifacts are committed after the check; unrelated work is never staged with them.
- Every emitted finding has a stable ID and remains open until exact independent verification.
- Guides point to exact source paths and IDs.
- `finding_guard.py` rejects incomplete scope, dangling references, missing outcomes, and mutation
  of committed lifecycle artifacts.
- Only independent verification may call work resolved.
- `open-threads` derives a disposable operational snapshot; it is not another state store.

Typical cycle:

```text
/extended-code-review
/impl-guide docs/audits/code-review-report-vN.md
/start-impl docs/impl-guides/...-impl-guide-YYYYMMDD-HHMM.md
/impl-verify docs/impl-guides/...-impl-guide-YYYYMMDD-HHMM.md
/redo-code-review
```

Use `/merge-reviews` only when several explicitly selected reports should feed one plan.
`/latest-changes-review` stays chat-only when clean and saves a small report when it finds work.

**Your code goes to a second provider.** When every card of a review cycle is verified, a model of the
family that did not write the code looks for edge cases and regressions before the cycle closes: OpenAI
(Codex) reads what Claude wrote, Anthropic (Claude) reads what Codex wrote. It gets the tracked files of
the change's base and head and the Goal and Business acceptance criteria sections of your Goal document,
without history, untracked files, plans or reports. To stop it, add the file
`.plumbrule/second-model-off`, committed or only in the main checkout. It runs its trials in the native
macOS sandbox; on another system each cycle gets only a warning. A missing program, login, subscription
or limit is a warning in the report too, never a stop.

These two code reviews include Ponytail's complexity lens by default: `ponytail-audit` for the
full review and `ponytail-review` for the selected diff. `/start-impl` uses Ponytail's minimal
implementation ladder within its accepted cards. The three upstream skills are bundled as
instructions, so no separate plugin install is required. Scope, required tests and lifecycle
reports remain owned by plumbrule; see [Ponytail integration](references/ponytail-integration.md)
for the pinned revision and boundaries.

## Installation

```bash
git clone https://github.com/mkoslacz/claude-skills.git ~/claude-skills
cd ~/claude-skills
python3 -m pip install markdown-it-py
./install.sh
```

`finding_guard.py` — the lossless check every lifecycle skill runs — reads Markdown with an
implementation of CommonMark rather than a scanner of its own, so `markdown-it-py` is a runtime
dependency, not a dev extra. Without it the guard exits on its first line with that install
instruction, and `install.sh` warns when the `python3` it finds cannot import it. The command
names that interpreter explicitly: a bare `pip` may belong to a different Python than the
`python3` both `install.sh` and every skill's guard invocation resolve from `PATH`, and on such a
machine the documented instruction succeeds while the guard still will not start (`IV-16`).

`install.sh` creates safe symlinks for every discovered `*/SKILL.md` in:

- `~/.claude/skills/`
- `~/.codex/skills/`

It replaces its own links and any dangling link in the slot; it never touches a foreign link
that still resolves. `./uninstall.sh` removes those same links, plus a dangling link whose dead
target's basename still matches the skill name — one recorded under a different name is left
untouched.

## Structure

```text
{skill}/SKILL.md
{skill}/references -> ../references
references/                  shared and on-demand instructions
references/finding_guard.py  derived lossless lifecycle check
docs/audits/                 versioned reviews
docs/impl-guides/            plans, implementation and verification reports
docs/learnings/              evidence-only session retrospectives; not lifecycle artifacts
brain-memory/setup/          portable shared-memory bootstrap
tools/skill_payload_budget.py
version.txt
```

## Report locations

| Artifact | Path |
|---|---|
| Code/product/UX/conversion/legal review | `docs/audits/{type}-review-report-v{N}.md` |
| Merged review | `docs/audits/merged-review-v{N}.md` |
| Open-thread snapshot | `docs/audits/open-threads-YYYYMMDD-HHMM.md` |
| Implementation guide | `docs/impl-guides/{scope-stem}-impl-guide-YYYYMMDD-HHMM.md` |
| Implementation report | `docs/impl-guides/{scope-stem}-impl-report-YYYYMMDD-HHMM.md` |
| Verification report | `docs/impl-guides/{scope-stem}-verify-report-YYYYMMDD-HHMM.md` |

Every repeatable producer carries a minute stamp. A retry, a partial reimplementation, or a
re-verification writes a **new** file whose `## Handoff` `Source:` names the exact predecessor path;
a committed artifact is never edited. Two runs inside the same minute collide and fail closed on the
immutability guard — that is the accepted residual, not a bug to work around with a counter.

## Shared brain memory

`brain-memory` connects Codex, Claude Code, and OpenClaw to Mateusz's local Obsidian `AI/`
memory. The vault path is machine-local and resolved as `brain-memory/SKILL.md` says.

```bash
cd brain-memory/setup
./setup.sh --vault "/absolute/path/to/brain" --agents codex,claude --dry-run
./setup.sh --vault "/absolute/path/to/brain" --agents codex,claude --apply
./doctor.sh
./doctor.sh --session-quality
```

Local vault access and semantic MCP connectivity are separate. Use `--skip-mcp` until the SSH
host identity and Tailscale endpoint are independently verified.

## Development

```bash
# Python 3.12+ (pyproject's requires-python) must resolve first, with the pinned ruff and coverage installed for it.
# An inherited VIRTUAL_ENV or PYTHONPATH from another project silently swaps that interpreter: clear both, then
# confirm `python3 -c "import markdown_it, coverage"` still resolves and restore them if it does not — where the
# project virtualenv is empty, that inherited PYTHONPATH is what supplies markdown_it, coverage, ruff and mypy.
# One process per test module, each its own coverage run --branch, combined into one dataset.
python3 tools/concurrent_test_run.py
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91
python3 -m coverage report --include='tools/*' --fail-under=83
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83
python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85
python3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
```

**The published local block is the permanent release gate.** GitHub runs the same suite on Linux
since 16.14.2, four modules at once within 90 minutes. There the tests that need the macOS sandbox
are skipped, and so is the `references/scratch_workspace.py` floor they cover: only this block, run
on macOS, answers for both.
The Python-matrix and force-push-exemption questions have no executing CI subject under this policy.
Read CI workflow-scoped with `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs`,
never whole-account `gh run list`, which counts `Dependabot Updates` successes alongside this
workflow's own failures.

This block answers whether a line executed, never whether anything would notice if it stopped
working: every floor above is scoped to a source path, so a dead assertion inside a test body moves
none of them and a green run does not prove the assertion is alive.

The skill-body target is 48,000 bytes — raised from 43,900 on 2026-09-07
(`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`), re-derived once
`design-prototype`'s `TARGET_EXEMPTIONS` entry left with its skill's extraction, with its full
reasoning recorded beside `TARGET_BYTES` and the
figure checked against that constant by `tests.test_version_consistency` — and the hard cap is 50,000 bytes. The hard cap is
waiver-free; the target's reviewed exemptions are recorded with their measurement in
`tools/skill_payload_budget.py` (`TARGET_EXEMPTIONS`) — currently empty — which is the source of
truth for which skills are exempt and their current byte counts — the tool fails when a recorded
exemption goes stale. Inspect real worker prompts or loaded references when their cost matters.
