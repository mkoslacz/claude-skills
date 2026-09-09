*plumbrule v14.0.0*

# Implementation guide — read the current register row

**Generated:** 2026-09-09 19:49:35
**Toolkit version:** 14.0.0
**Source:** `docs/audits/operator-findings-20260908-2230-round-25-package.md`
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`

## Triage notes

This guide owns the remaining register-reader work in `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12`. The operator explicitly ordered this narrow repair on 2026-09-09. Round 26's IMPL-12 is re-covered here with explicit ownership of `tools/round_close.py`. Its old admission is not replayed against today's unrelated changes. Round 26's IMPL-11 is superseded by round 27's independently verified IMPL-4.

**Deliberately not carded here, and named so the absence is not read as completion.** `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-01`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-02`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-03`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-04`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-05`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-06`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-07`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-08`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-09`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-10`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-11`, `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-13`: their existing delivery and verification chains remain authoritative; this narrow operator-requested guide does not replan them.

The operator's D-07 flow-repair authority and current instruction to fix enforcement before further rounds apply. This is a direct repair with an independent check after integration; it makes no protected-admission claim. The stable Goal, First guide and Parent cycle identities above are retained.

### IMPL-1: Select the current row across split register tables

**Source:** docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12
**Severity/Priority:** medium
**Workstream:** A — register reading
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 3436 tests in 269.2s across 57 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `98ac37b`; `tests.test_round_close`: unmeasured.

#### Context

The source describes a split ledger and a previous card without ownership of its actual implementation file. The current progress reader scans beyond the first table, but replay still uses the first table's final row. The executable reading below shows the disagreement on a throwaway ledger. The source's static proxy is retained for provenance; the behavioural reading distinguishes the repair.

#### Reading at guide time

Source reading: ``python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tools import round_close as rc;b=chr(124);p=pathlib.Path('docs/cycle-state/review-cycle-delivery-20260904-2130-ledger-20260904-2130.md');l=p.read_text().splitlines();s,e=rc._table_bounds(l,rc.LEDGER_HEADER,step='read');cell=lambda r:[c.strip() for c in r.strip().strip(b).split(b)];rows=[cell(r) for r in l[s+2:e]];nums=[int(cell(x)[0]) for x in l if x.startswith(b+' ') and cell(x) and cell(x)[0].isdigit()];print({'iters_in_the_first_table':[r[0] for r in rows],'newest_iter_in_the_file':max(nums)})"`` — run from the repository root; proxy: table rows recognised by a leading bar character; negative control: `references/review-lifecycle.md`, which carries no iteration ledger → `RoundCloseError`

Value at emission: ``{'iters_in_the_first_table': ['0', '1', '2', '3', '4', '5', '6', '13', '14', '15', '16', '17', '18', '19', '21', '22', '23', '24'], 'newest_iter_in_the_file': 24}``

Corrected behavioural reading over this card's `tools/round_close.py`: ``python3 -c 'import tempfile;from pathlib import Path;from tools import round_close as rc;from contextlib import ExitStack;s=ExitStack();d=Path(s.enter_context(tempfile.TemporaryDirectory()));p=d/'"'"'ledger.md'"'"';p.write_text(chr(10).join([rc.LEDGER_HEADER+'"'"' Progress '"'"'+chr(124),chr(124)+'"'"'---'"'"'+chr(124)+'"'"'---'"'"'+chr(124),chr(124)+'"'"' 24 '"'"'+chr(124)+'"'"' **ELI5:** older '"'"'+chr(124),'"'"''"'"','"'"'# Later observation'"'"','"'"''"'"',chr(124)+'"'"' 25 '"'"'+chr(124)+'"'"' **ELI5:** newest '"'"'+chr(124)]));print({'"'"'replay_iter'"'"':rc._last_row(p,rc.LEDGER_HEADER,step='"'"'probe'"'"')[0],'"'"'progress'"'"':rc.read_progress_cell(p)});s.close()'``

Value at guide time: ``{'replay_iter': '24', 'progress': '**ELI5:** newest'}``

Negative control: a document without an iteration header must raise `RoundCloseError`; it must never become a ledger merely because it contains a numeric table.

#### What to do

1. Make the shared table selection cover matching tables and appended headerless register blocks. For an iteration ledger, select the greatest nonnegative Iter value across those blocks.
2. Use that selection consistently in progress display, replay and append/idempotence. For registers without an Iter column, the current row is the last row in file order across matching blocks.
3. Preserve the register's schema, reject malformed selected rows, and ignore unrelated explicitly headed tables. Keep append writes inside the selected register block.

#### Scope

- Files: `tools/round_close.py`, `tests/test_round_close.py`
- Dependencies: none

#### Definition of Done

- [ ] The behavioural reading prints exactly `{'replay_iter': '25', 'progress': '**ELI5:** newest'}`.
- [ ] Repeated headers, headerless blocks and a physically earlier greatest iteration produce the same current row for display and replay.
- [ ] Append finds an existing identity in any matching block and writes no duplicate.
- [ ] Unrelated tables cannot become the selected register, and malformed selected rows refuse by name.
- [ ] Existing tests pass and new tests cover those behaviours.
- [ ] `python3 tools/concurrent_test_run.py` and the complete published permanent local gate block pass after integration.

#### Edge cases

- An empty first table followed by a valid matching block is readable.
- A table with no matching header refuses instead of treating arbitrary prose as a row.
- A newest row with a missing cell refuses instead of returning an older valid row.
- Repeating an existing append request leaves register bytes unchanged.

#### Test scenarios

- **Unit:** two split blocks with Iter 24 then 25 yield 25; reversing their order still yields 25.
- **Integration:** the display and replay readers consume the same latest row from a copied live ledger with a later headerless observation.
- **Regression:** stage-row append is idempotent across repeated stage headers and does not enter surrounding prose.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One owner changes the shared helper and its tests; no parallel edit touches either file.

### Guide execution wave 1 (sequential)

- **Agent 1 — Workstream A — register reading** — IMPL-1 — files: `tools/round_close.py`, `tests/test_round_close.py` — complexity: M — reasoning: high

### Guide execution wave 2 (sequential) — Integration

- Orchestrator: integrate the repair, run the permanent full local gate block, then obtain independent verification of IMPL-1 and the source observable.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | M | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 sequential | integration | M | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — references/gate-depth.md admits no gate point below full` | `full — references/gate-depth.md admits no gate point below full` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20260908-2230-round-25-package.md`
- Scope: `docs/audits/operator-findings-20260908-2230-round-25-package.md#OP-12`
- State: `planned`
- Evidence: reading executed before implementation at `6c0ea0a`; permanent full suite baseline is operator-provided at `98ac37b`.
- Next: implement this guide, then independently verify it.
