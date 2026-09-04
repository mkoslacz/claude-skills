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
- `design-prototype/` owns the tested executable HTML ↔ `.fig` pipeline.
- `brain-memory/setup/` owns the portable local-vault bootstrap.

Review tracking is Markdown-authoritative. Use `references/review-lifecycle.md`: exact paths,
stable IDs, Git, one short handoff, and the lossless check (which needs `markdown-it-py`). The checker derives a
graph in memory and persists nothing. Do not recreate a graph store, sidecar, registry, receipt, or
second state store.

## Skills

| Group | Skills |
|---|---|
| unassigned | kickstart, learn-project, toolkit-help, session-learnings |
| review | extended-code-review, redo-code-review, latest-changes-review, pragmatic-review, tests-review, merge-reviews, open-threads |
| delivery | operator-brief, impl-guide, start-impl, impl-verify, outcome-review, review-cycle, add-to-cycle, guide-me, progress-status, ingest-learnings |
| experience | product-review, ux-review, conversion-review, legal-review |
| design | design-prototype |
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

Resolve `vault_root` only from
`${XDG_CONFIG_HOME:-~/.config}/brain-memory/config.json`. For relevant work, read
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
# Node 22 must be on PATH: this suite shells out to node and refuses any other major.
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
cd design-prototype/tools
npm ci
npm_audit_evidence_dir="$(mktemp -d)"
NPM_AUDIT_RAW="${npm_audit_evidence_dir}/audit.raw.json"
NPM_AUDIT_STDERR="${npm_audit_evidence_dir}/audit.stderr.log"
NPM_AUDIT_STATUS="${npm_audit_evidence_dir}/audit.status"
NPM_AUDIT_NORMALIZED="${npm_audit_evidence_dir}/audit.normalized.json"
set +e
npm audit --json > "$NPM_AUDIT_RAW" 2> "$NPM_AUDIT_STDERR"
npm_audit_status=$?
set -e
printf '%d\n' "$npm_audit_status" > "$NPM_AUDIT_STATUS"
node quality/check-npm-audit.js "$NPM_AUDIT_RAW" \
  --stderr "$NPM_AUDIT_STDERR" \
  --exit-status "$NPM_AUDIT_STATUS" \
  --normalized-output "$NPM_AUDIT_NORMALIZED"
# On Node 22 this command spawns a nested full-suite coverage run bounded at 300000 ms; every other major skips it.
npm run test
# Node.js 22 must be selected on PATH for comparable native coverage.
# The cause is measured rather than assumed: later V8 versions can change branch counters
# without changing product behaviour, while the recorded floors sit tight, so a downward
# drift has nowhere to go. `design-prototype/tools/README.md` owns that account; it is
# cross-referenced, never restated here, because a figure copied into prose goes stale with
# nothing to redden it. An unsupported major does not quietly skip — it exits
# `NODE_COVERAGE_RUNTIME_UNSUPPORTED` by name.
npm run test:coverage
npm run format:check
npm run lint
```

**No CI run has ever executed this block.** Every recorded `.github/workflows/tests.yml` run
concludes `failure` in the same second it started with zero jobs, so the block above
is the release gate until a `tests.yml` run reports `jobs.total_count > 0`.
Read CI workflow-scoped with `gh api repos/:owner/:repo/actions/workflows/tests.yml/runs`,
never whole-account `gh run list`, which counts `Dependabot Updates` successes alongside this
workflow's own failures.

This block answers whether a line executed, never whether anything would notice if it stopped
working: every floor above is scoped to a source path, so a dead assertion inside a test body moves
none of them and a green run does not prove the assertion is alive.

`SKILL.md` target: 43,900 bytes, raised from 37,000 on 2026-09-04
(`docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md#OP-01`); it is an operator
decision taken against the measurement — both formula inputs give 41,000 — and its full reasoning,
including why it stops 42 B below the exemption cliff, is recorded beside `TARGET_BYTES`.
`tests.test_version_consistency` fails when the two disagree. Hard cap: 50,000 bytes with no waivers. The target's reviewed
exemptions are recorded with their measurement in `tools/skill_payload_budget.py`
(`TARGET_EXEMPTIONS`), which is the source of truth for which skills are exempt and their current
byte counts — the tool fails when a recorded exemption goes stale. Put detailed multi-area
checklists in on-demand shared references.

Current version: see `version.txt` — this file never repeats the number. Active skills do not
read or write the retired graph archive.

Execution is runtime-neutral. `references/runtime-execution.md` solely owns task-class routing,
capability/profile resolution, workspace/recovery, protected admission, and fallback; this entrypoint
keeps no vendor or retry matrix. `references/review-lifecycle.md` owns durable evidence and compact
projection, while `references/prototype-delivery-phase-machine.md` and its executable oracle own the
frozen terminal attestation. Every in-loop guide/report copies the same Goal doc, First guide, and
Parent cycle identity; IV/EFF/full replans never mint another package.
