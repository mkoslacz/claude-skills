*plumbrule v12.0.1*

# Implementation guide — the chain-head checker must stop reading lineage out of a filename

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md`
**Generated:** 2026-09-02 17:34:12 CEST
**Severity filter:** low
**Start profile:** default
**Target:** /Users/botmateusz/workspaces/claude/claude-skills
**Base commit:** `d282efa`

## Why this guide exists

`docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01` is a live block, not
a latent defect. `references/review-lifecycle.md`'s `## Artifact names` now mints
`{scope-stem}-{role}-YYYYMMDD-HHMM.md` and states that nothing reads ancestry out of a name, while
`tests/test_report_content_contract.py`'s `chain_head_violates` requires an implementation report's
`Previous verification-chain head` to start with the guide's own filename stem. The two cannot both
hold, and `start-impl`'s repair contract requires exactly the value the checker refuses, so the
stranded-work-recovery repair round cannot write a legal implementation report until this lands.

The operator chose this repair over narrowing the naming rule or omitting the field.

---

### IMPL-1: Derive the chain-head relation from the report's own fields, not its filename prefix

**Source:** `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01`
**Severity/Priority:** critical
**Workstream:** A — chain-head lineage derivation
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `python3 tools/concurrent_test_run.py` → `Ran 1961 tests in 228.9s across 47 modules (2 failed)`, measured at `50c1b1b5e8c3b6750bb73129df1a7e967b086e11` and admitted here because the command is the whole-tree command and that commit is reachable from `d282efa`. The two failing modules are `tests.test_skill_behaviour` (10, stale context-budget fixture) and `tests.test_dependency_contract` (1, host toolchain drift); neither is this card's.

#### Context

`chain_head_violates(guide, head)` at `tests/test_report_content_contract.py:2848` ends
`return not head_path.startswith(f"{stem}-verify-report-")`, where `stem` is the guide basename minus
`.md`. Its docstring calls this "the filename-prefix proxy". Under the chained naming rule the proxy
was sound, because a verification report's basename literally began with its guide's basename. Under
`references/review-lifecycle.md`'s `## Artifact names` it is not: a verification report of
`stranded-work-recovery-impl-guide-20260902-0939.md` is now
`stranded-work-recovery-verify-report-20260902-1555.md`, which shares the guide's **scope stem** but
not its full basename.

The proxy is a proxy for a relation the report already states exactly. Every implementation report
carries a `Source guide` field and a `Previous verification-chain head` field, and the verification
report at that head carries its own `Source:` naming the guide it verified. That is where
`## Artifact names` says lineage lives, and it is what `references/finding_guard.py` already parses.

`CHAIN_HEAD_REPORT_ROLE` scopes the rule to implementation reports, which is why the verification of
`IMPL-7` could not have caught this: the verifier's own stem-minted report was never a subject.

#### Reading at guide time

**Copied verbatim from the source's `## Expected effects` row.**

*Read how:* `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_report_content_contract import chain_head_violates as v;G='docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md';H='docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md';O='docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-verify-report-20260902-1555.md';print({'stem_minted_head_refused':v(G,H),'chained_head_accepted':not v(G,O)})"`

*Value at emission:* `{'stem_minted_head_refused': True, 'chained_head_accepted': True}`

#### What to do

1. Replace the filename-prefix test in `chain_head_violates` with a **scope-stem** comparison that
   admits both naming rules: derive each path's scope stem by stripping every trailing
   `-(impl-guide|impl-report|verify-report)-\d{8}-\d{4}` group from its basename, and require the
   head's stem to equal the guide's stem. A chained head still passes, because stripping its trailing
   groups yields the same stem; a stem-minted head now passes too.
2. Keep every other half of the predicate exactly as it is: `none` with or without a trailing reason
   never violates; a `guide` value that is empty or does not end `.md` still makes any path-naming
   head a violation rather than a silent pass; the head must still carry the `-verify-report-`
   role marker.
3. Update the docstring: it currently promises "the filename-prefix proxy", which will no longer be
   what the code does. State the scope-stem rule and cite `references/review-lifecycle.md`'s
   `## Artifact names` as the reason both shapes are admitted.
4. Add a test asserting **both directions** on real path shapes: a stem-minted head for a guide is
   admitted, a chained head for the same guide is admitted, and a head whose stem belongs to a
   **different** guide is still refused. The third assertion is what stops the repair widening into
   "any verification report is a legal head".
5. Add a non-vacuity control proving the refusal arm still bites: a head with the right stem but no
   `-verify-report-` marker, and a head for an unrelated stem, both violate.
6. Change no other predicate, no fixture, and no committed artifact.

Follow the pattern in: the module's existing two-direction guards, which pair an admitted shape with
a refused one in the same test rather than asserting only the happy path.

#### Scope
- Files: `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The source's `Read how`, re-run unchanged, returns `{'stem_minted_head_refused': False, 'chained_head_accepted': True}`.
- [ ] A head whose scope stem belongs to a different guide still returns `True` from `chain_head_violates`, asserted by a test.
- [ ] A head lacking the `-verify-report-` role marker still returns `True`, asserted by a test.
- [ ] `none` and `none — <reason>` both still return `False`.
- [ ] An empty or non-`.md` `guide` value with a path-naming head still returns `True`.
- [ ] The docstring no longer claims a filename-prefix proxy and names the scope-stem rule.
- [ ] `python3 -m unittest tests.test_report_content_contract` is green apart from nothing new; the module's pre-existing state is `OK`.
- [ ] `python3 tools/concurrent_test_run.py` shows no failing module beyond the two in the recorded baseline.
- [ ] `python3 references/finding_guard.py check --root . --base HEAD`, `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` each exit `0`.
- [ ] No file under `docs/` is modified.

#### Edge cases

- **A stem-minted head for its own guide is admitted, and the previously blocked report becomes writable.** Falsifiable by re-running the source's reader: `stem_minted_head_refused` must move `True` → `False`.
- **A chained head for its own guide is still admitted.** The repair must not trade one naming rule for the other; both are legal input because committed names are never renamed.
- **A head belonging to a different guide is still refused.** Without this the repair converts a real constraint into a tautology, which is the failure mode the original proxy existed to prevent.
- **A head with the correct stem but no `-verify-report-` marker is refused.** The role marker is the half of the check that is not about lineage and must survive.
- **`none` is still never a violation**, with or without a trailing reason, so a first-attempt report is unaffected.
- **Not testable, and why:** that no *other* shipped predicate derives lineage from a filename cannot be proven by this card — `IMPL-7`'s own reader claimed `0` such sites and was blind to this one because it matched only `split`/`rsplit` forms. This card fixes the site that is blocking; a census of the class is a separate finding and is deliberately not claimed here.

#### Test scenarios

- **Unit:** `chain_head_violates(guide, stem_minted_head)` returns `False` and `chain_head_violates(guide, chained_head)` returns `False`, for one real guide path; a change that admitted only one shape fails the other assertion.
- **Unit:** `chain_head_violates(guide, head_of_another_guide)` returns `True`; a repair that stripped the comparison entirely fails here.
- **Unit:** `chain_head_violates(guide, "docs/impl-guides/stranded-work-recovery-impl-report-20260902-1500.md")` returns `True` — right stem, wrong role marker.
- **Unit:** `chain_head_violates("", head)` and `chain_head_violates("notmarkdown", head)` both return `True`.
- **Integration:** with the previously refused report staged, `tests.test_report_content_contract.ChainHeadInImplementationReportsTests` is green, and the whole module still reports `OK`.

#### Dependencies
- Blocked by: none
- Blocks: the stranded-work-recovery repair round, which cannot write a legal implementation report until this lands

---

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. One card, one agent, one
wave; the card is `high` because it changes a shipped guard whose over-widening would silently retire
a real constraint.

### Guide execution wave 1 — `high` (sequential)
- **Agent 1 — Workstream A: chain-head lineage derivation** — IMPL-1 — files: `tests/test_report_content_contract.py` — complexity: S — reasoning: high

### Guide execution wave 2 (sequential) — Integration
- Run the full gate block once and resolve conflicts

The lane cells are fail-closed: this repository declares no `fast` or `wave` lane, and
`docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md` records the measured recall
admission that keeps every gate point at `full`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 1 | 1 | S | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 0 | S | high | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills` | `full — repository declares no fast lane` | `full — repository declares no wave lane` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md`
- Scope: `docs/audits/operator-findings-20260902-1733-chain-head-filename-proxy.md#OP-01`
- State: `planned`
- Evidence: `d282efa` — one card over the single operator finding; the card carries the finding's own `Read how` and `Value at emission` verbatim, and its DoD pins both directions so the repair cannot widen into admitting any verification report as a legal head
- Next: `/start-impl docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md IMPL-1`
