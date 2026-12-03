# plumbrule

This is the Codex entry point for a 29-skill, Markdown-first review toolkit. Read
[`CLAUDE.md`](CLAUDE.md) for full project intelligence.

## Architecture

- Skills are discovered from `*/SKILL.md`.
- Every skill has `references -> ../references`.
- Shared procedures live under `references/`.
- Reviews live in `docs/audits/`; guides and delivery evidence in `docs/impl-guides/`.
- Evidence-only session retrospectives live in `docs/learnings/`, outside the lifecycle graph.
- `version.txt` is the single semver source.
- `brain-memory/setup/` owns the portable local-vault bootstrap.

Review tracking is Markdown-authoritative. Use `references/review-lifecycle.md`: exact paths,
stable IDs, Git, one short handoff, and the lossless check (which needs `markdown-it-py`). The checker derives a
graph in memory and persists nothing. Do not recreate a graph store, sidecar, registry, receipt, or
second state store.

## Skills

| Group | Skills |
|---|---|
| unassigned | kickstart, learn-project, toolkit-help, session-learnings, pr-export |
| review | extended-code-review, redo-code-review, latest-changes-review, pragmatic-review, tests-review, merge-reviews, open-threads |
| delivery | operator-brief, impl-guide, start-impl, impl-verify, outcome-review, review-cycle, add-to-cycle, guide-me, progress-status, ingest-learnings, toolkit-repair |
| experience | product-review, ux-review, conversion-review, legal-review |
| memory | brain-memory, session-wrap-up, vault-review, handover, memory-curate |

## Working conventions

- Keep skill instructions and repository-facing artifacts in English.
- Preserve product-language UI copy and fixtures.
- Read existing shared references before adding instructions.
- Never overwrite old reports; write a new version.
- Prefer explicit artifact paths; file discovery is not identity.
- Only independent verification may mark work resolved.
- Run `finding_guard.py check --root . --base HEAD` after producing lifecycle artifacts.
- Commit new lifecycle artifacts after that check; stage no unrelated work.
- Run `./install.sh` after skill changes.
- Preserve unrelated user changes in dirty worktrees.

## Shared brain memory

Resolve `vault_root` from `brain_memory.vault_root` in
`${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json`; setup and doctor retain the legacy
`brain-memory/config.json` fallback. For relevant work, read
`AI/__manifest.md`, `AI/Working-Agreement.md`, and `AI/Owner-Profile.md`, then search
`AI/Sessions/` before starting from zero. Durable decisions and non-obvious outcomes are consciously
routed to their canonical source and recorded once under `AI/Sessions/`. Never write to
`Drafts/`, `Quicknotes/`, or `Dashboards/`; `Bot/Inbox/` deliberately dispatches OpenClaw.
Treat local vault and MCP/network availability as separate states.

## Quality gates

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

**The published local block is the permanent release gate.** The operator confirmed on
2026-09-09 that GitHub Actions billing for this private repository is unpaid. No CI run has
executed this block: recorded `.github/workflows/tests.yml` runs fail immediately with zero jobs.
The Python-matrix and force-push-exemption questions have no executing CI subject under this policy.
Read CI workflow-scoped with `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs`,
never whole-account `gh run list`, which counts `Dependabot Updates` successes alongside this
workflow's own failures.

This block answers whether a line executed, never whether anything would notice if it stopped
working: every floor above is scoped to a source path, so a dead assertion inside a test body moves
none of them and a green run does not prove the assertion is alive.

`SKILL.md` target: 48,000 bytes, raised from 43,900 on 2026-09-07
(`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-04`); the exemption that
previously bounded the number left with `design-prototype`'s extraction, so the target is
re-derived from the largest surviving skill (`start-impl/SKILL.md`, 43,350 B x 1.10, rounded up),
with the alternative weighed and rejected recorded beside `TARGET_BYTES`.
`tests.test_version_consistency` fails when the two disagree. Hard cap: 50,000 bytes with no waivers. The target's reviewed
exemptions are recorded with their measurement in `tools/skill_payload_budget.py`
(`TARGET_EXEMPTIONS`) — currently empty — which is the source of truth for which skills are exempt
and their current byte counts — the tool fails when a recorded exemption goes stale. Put detailed
multi-area checklists in on-demand shared references.

Current version: see `version.txt` — this file never repeats the number. Active skills do not
read or write the retired graph archive.

Execution is runtime-neutral. `references/runtime-execution.md` solely owns task-class routing,
capability/profile resolution, workspace/recovery, protected admission, and fallback; this entrypoint
keeps no vendor or retry matrix. `references/review-lifecycle.md` owns durable evidence and compact
projection, while `references/prototype-delivery-phase-machine.md` and its executable oracle own the
frozen terminal attestation. Every in-loop guide/report copies the same Goal doc, First guide, and
Parent cycle identity; IV/EFF/full replans never mint another package.
