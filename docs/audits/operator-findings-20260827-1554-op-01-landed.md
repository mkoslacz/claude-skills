# Operator findings — OP-01 landed by direct commit

**Generated:** 2026-08-27 15:54:44 CEST
**Toolkit version:** 12.0.0
**Source:** `docs/audits/operator-findings-20260827-1404-learning-ingest.md#OP-01`
**Target:** /Users/botmateusz/workspaces/claude/claude-skills

The operator directed the repair down the direct-commit route rather than a planning cycle: the
change is one sentence in two skills plus the guard that should have covered them, and a full
guide/implement/verify round costs more than the change. No active guide plans `OP-01`, and no
contrary decision exists for it, so `landed` is the applicable closure and its three tail cells are
produced here in the same pass.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260827-1404-learning-ingest.md#OP-01` | landed | operator | The defect was a missing rule, not declined work. `outcome-review/SKILL.md` and `redo-code-review/SKILL.md` both mandate `references/runtime-execution.md` → `## Protected independent admission`, whose `direct_launch_receipt` is a code-owned artifact of the launch itself, and neither fresh-session section said the run must be a launched sub-agent. Both now state it, and the guard that pins the rule no longer reads one file by name: it derives its subject set from the tracked skill inventory crossed with the contract heading, so the next skill to mandate admission is covered the day it does. `redo-code-review/SKILL.md` is byte-neutral across the change, so no recorded context maximum moved. | a skill mandating `## Protected independent admission` again carries a fresh-session section with no launch requirement — the reader below returns a non-empty list | `ea236356a5a707927461a55f8aa64b2e7156a2db` | `python3 -c "import re,subprocess as s;fs=s.run(['git','grep','-l','-F','Protected independent admission','--','*/SKILL.md'],capture_output=True,text=True).stdout.split();sec=lambda t:[x for x in re.split(r'(?m)^#{2,4} ',t) if x.lower().startswith('fresh session')];print(sorted(f for f in fs if not re.search('launch',' '.join(sec(open(f,encoding='utf-8').read())),re.I)))"` | `[]` |

## Delivery evidence

The commit was resolved from Git, never typed: `git cat-file -e
ea236356a5a707927461a55f8aa64b2e7156a2db^{commit}` exits 0, and a content search for a symbol the
fix introduced — `git log -S'test_every_admission_mandating_skill_requires_a_launched_sub_agent' --
tests/test_runtime_execution_contract.py` — returns exactly that one commit.

The reading is differential, not a single post-hoc value. The rev-aware equivalent of the `Read how`
above (substituting `git show <rev>:<path>` for the working-tree read, over the same bytes) returns:

| Revision | Value |
|---|---|
| `ea236356a5a707927461a55f8aa64b2e7156a2db^` | `['outcome-review/SKILL.md', 'redo-code-review/SKILL.md']` |
| `ea236356a5a707927461a55f8aa64b2e7156a2db` | `[]` |
| working tree | `[]` |

Non-inertness of the new guard was measured by reverting each skill's wording in turn, scoped to the
module that carries the guard. Baseline `tests.test_runtime_execution_contract` ran 127 tests `OK`;
each mutation reddened exactly
`test_every_admission_mandating_skill_requires_a_launched_sub_agent` at that skill's own subTest;
each restore was byte-identical (`cmp`), and the module returned to 127 `OK`.

Gate block as `CLAUDE.md` publishes it, run in a venv holding the manifest's exact dev pins with
`PYTHONPATH` unset: `tools/concurrent_test_run.py` 1,737 tests across 38 modules, 0 failed; the four
coverage floors, `finding_guard.py check`, `skill_payload_budget.py`, `ruff format --check`, `ruff
check`, `mypy` and `shellcheck` each exit 0; `npm ci`, the npm-audit policy check, `npm run test`
(359 tests, 354 pass, 0 fail), `npm run test:coverage`, `npm run format:check` and `npm run lint`
each exit 0 on Node 22.22.3.

A first run of the same block on the ambient interpreter failed
`test_the_installed_dev_tools_match_the_declared_exact_pins` with `DEV_DEPENDENCY_MISMATCH: ruff is
pinned to 0.16.0 but 0.16.2 is installed; coverage is pinned to 7.15.2 but 7.15.4 is installed`.
That is host toolchain drift, not a property of this change, and it is the live case
`docs/audits/code-review-report-v15.md#CR-05` names; it is recorded here rather than silently
re-run, because the green result above comes from the pinned venv and not from that host set.

## Handoff
- Source: `docs/audits/operator-findings-20260827-1404-learning-ingest.md#OP-01`
- Scope: `docs/audits/operator-findings-20260827-1404-learning-ingest.md#OP-01`
- State: `verified`
- Evidence: `ea236356a5a707927461a55f8aa64b2e7156a2db` — differential `Read how` at `^` and at the commit returning different values, two byte-identical-restore revert probes, and the full documented gate block green in the pinned venv
- Next: `none`
