# Implementation Guide — wire open-work derivation into the process

**Source report:** `docs/audits/operator-findings-20260803-0908.md`
**Generated:** 2026-08-03 09:09
**Severity filter:** low (all findings become cards)
**Toolkit version:** 5.3.2

Two findings, two cards, one workstream (both touch skill instructions plus the same contract-test
module; splitting them would put two agents in `tests/test_lightweight_contract.py`).

### IMPL-1: session-wrap-up derives the open set before closing a session

**Source:** `docs/audits/operator-findings-20260803-0908.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — process wiring
**Reasoning tier:** standard

#### Context
`finding_guard.py open` exists but nothing mandates running it; a session can end with open
findings and no trace in the wrap-up. session-wrap-up is the natural checkpoint: it already runs at
the end of every session and records context for the next one.

#### What to do
1. In `session-wrap-up/SKILL.md`, add one step to its procedure: when the working repository
   carries lifecycle artifacts (a `docs/audits/` or `docs/impl-guides/` directory exists), resolve
   `references/finding_guard.py` relative to the skill and run `open --root .`; include the derived
   open count and the exact `path#ID` refs in the wrap-up output and saved session context, and
   point to `/open-threads` when the count is non-zero. Keep it conditional — the skill also runs
   in repositories without the lifecycle, where the step must silently not apply.
2. Match the existing instruction style of that SKILL.md (short imperative steps); keep the file
   well under its byte budget.
3. Pin the wiring in `tests/test_lightweight_contract.py`: session-wrap-up's SKILL.md must name
   `finding_guard.py` and the `open` command (follow the module's existing literal-wiring test
   pattern for other skills).

#### Scope
- Files: `session-wrap-up/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] session-wrap-up documents the conditional `open` checkpoint with output included in the
      wrap-up and session context
- [ ] Contract test pins the wiring (removing the step turns it red)
- [ ] Payload budget and full Python gates pass

#### Edge cases
- Repository without lifecycle directories — step does not apply, no error.
- Non-Git directory — `open` without `--base` still works (pure derivation); the step must not
  instruct passing a base.

#### Test scenarios
- **Unit:** contract test asserts the literal wiring in the SKILL.md.
- **Integration:** none beyond gates (instruction-only change).

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: open-threads sweeps unmerged branches carrying lifecycle artifacts

**Source:** `docs/audits/operator-findings-20260803-0908.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — process wiring
**Reasoning tier:** standard

#### Context
`check`/`open` read the working tree, so lifecycle artifacts existing only on unmerged branches
vanish from every derivation. Measured on this repository: 54 unmerged `codex/*` plus ~100
`worktree-agent-*` branches, several carrying `docs/audits/`/`docs/impl-guides/` commits absent
from `main`. The fix is visibility in the existing presentation artifact, not new state.

#### What to do
1. In `open-threads/SKILL.md`, add a procedure step per repository root: enumerate local branches
   not merged into the checked-out branch whose commits change `docs/audits/` or
   `docs/impl-guides/` relative to it. Give the exact commands (e.g.
   `git branch --format='%(refname:short)'` then per branch
   `git log --oneline <current>..<branch> -- docs/audits docs/impl-guides`); note the repo rule
   that paths are read as NUL records where parsing matters, and that branch enumeration must not
   check anything out.
2. Extend the skill's output template with a `## Unmerged lifecycle branches` section: one row per
   branch — branch name, commits ahead, lifecycle-doc commit count, newest lifecycle commit
   subject. State explicitly that the section is visibility only, creates no finding identity, and
   changes no workflow state (consistent with the skill's existing boundary wording).
3. Pin the wiring in `tests/test_lightweight_contract.py`: open-threads' SKILL.md must name the
   `## Unmerged lifecycle branches` section and the `docs/audits docs/impl-guides` log paths.

#### Scope
- Files: `open-threads/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] open-threads documents the branch sweep with exact read-only commands and the new template
      section, marked visibility-only
- [ ] Contract test pins the section name and sweep paths (removing either turns it red)
- [ ] Payload budget and full Python gates pass

#### Edge cases
- Repository with no extra branches — section renders empty or is omitted; the skill must say
  which (prefer: include with "none", so absence of the section is never ambiguous).
- Detached HEAD — sweep compares against the checked-out commit; command must not assume a branch
  name.

#### Test scenarios
- **Unit:** contract test asserts the literal wiring in the SKILL.md.
- **Integration:** none beyond gates (instruction-only change).

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.

### Round 1
- **Agent 1 — Workstream A: process wiring** — IMPL-1, IMPL-2 — files: `session-wrap-up/SKILL.md`,
  `open-threads/SKILL.md`, `tests/test_lightweight_contract.py` — complexity: S — reasoning:
  standard

### Round 2 (sequential) — Integration
- Full Python gates, payload budget, lossless check, commit.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1     | 1 | IMPL-1, IMPL-2 | S | standard | none |
| 2     | 1 sequential | integration | S | standard | Round 1 |

## Handoff
- Source: `docs/audits/operator-findings-20260803-0908.md`
- Scope: `docs/audits/operator-findings-20260803-0908.md#{OP-01,OP-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260803-0908-impl-guide-20260803-0909.md`
