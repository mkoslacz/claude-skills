# Implementation Report — merged-review-v1 impl guide 20260804-1108

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`
- **Source report:** `docs/audits/merged-review-v1.md`, projecting
  `docs/audits/operator-findings-20260804-1033.md` and
  `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837-verify-report-20260804-1041.md`
- **Result commit:** `2367f8e` for the card work; this report and the budget re-record land in the
  integration commit that follows it
- **Toolkit version:** 5.10.0
- **Runtime and workspace mode:** Claude Code. The session offered two sub-agent launch calls,
  `Agent` and `Workflow`. `Workflow` was chosen because it carries a **per-agent** `effort`, so each
  round's tier resolves both coordinates independently; `Agent` carries a model selector and no
  effort selector, which would have collapsed the effort half onto one session-wide value for all
  three rounds. `references/runtime-execution.md` Step 2 makes that opt-in the operator's, per turn —
  it was requested and granted in this turn and is not carried over from the previous round.
  Workspace mode: **shared working directory**, chosen over isolation because a worktree with
  `core.symlinks=false` materializes every `{skill}/references` symlink as a 13-byte text file and
  fails the symlink contract 18 times. All three rounds ran one agent each, so ownership never
  overlapped.
- **Reasoning tier applied:**
  - *Round 1, Workstream A (IMPL-1, IMPL-2)* — tier `standard` → **Sonnet 5** at effort **`xhigh`**,
    per-agent via `Workflow`. First-listed combination in the `standard` row; the within-row
    alternative `Opus 5 medium` answers a latency-sensitive workstream, which this is not.
  - *Round 1 follow-up (IMPL-2 hardening)* — tier `standard` → **Sonnet 5** at effort **`xhigh`**,
    per-agent. Same tier as the card it hardens; not an escalation, because IMPL-2 did not produce a
    `failed` outcome.
  - *Round 2, Workstream B (IMPL-3)* — tier `high` → **Opus 5** at effort **`xhigh`**, per-agent.
    First-listed combination in the `high` row. The within-row alternative (`Fable 5`) was considered
    and declined: no prior attempt at this tier produced a `failed` outcome, and adding a guard is
    not the "redesigning a guard or a lifecycle contract" case the calibration names.
  - *Round 3, Integration (IMPL-4)* — no sub-agent was launched. Run by the orchestrating session:
    model **Opus 5**, effort **`xhigh`** — a live value the operator stated when asked in this turn,
    deliberately not read from `~/.claude/settings.json`. Both coordinates named; neither inherited,
    because there is no launching call in this row.
  - No tier degraded, no card resolved off-table, and no round kept a mixed bundle, so no uplift is
    owed. The pre-launch session-wide-effort check is vacuous here by construction: `Workflow`
    resolves effort per agent, so no single value had to serve two tiers.
- **Agent bases:** Round 1 reported `7171b086e344a4252b7dccf5d12bf4702f3e8226`, expected `7171b08` —
  match. Round 1 follow-up reported the same hash — match. Round 2 reported
  `3876624e63d8568effa4ed49423eb2d068ed7a62`, expected `3876624` — match. No mismatch to resolve.
- **Baseline tests:** 280
- **Final tests:** 285 (+5)
- **Branch coverage (changed files):** N/A — no production Python changed. `references/finding_guard.py`
  and `tools/*` were untouched; the round's code is instruction Markdown plus pure assertions.
- **Mutation score (changed files):** N/A — no mutation harness is configured on the Python side.
- **Total cards:** 4 | ✅ 4 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. IMPL-2 and IMPL-3 share a defect *class* — text that
  ships with no guard at all — and the same test module, but they name different subjects, different
  observables and different remedies. Merging them would have been a theme merge, not a root-cause
  merge.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-1` | implemented | `3876624`; `references/runtime-execution.md` +474 B carrying all four required clauses; `grep -cin "off-scale\|not a value the chosen call\|outside that enumerated set"` 0 → 2; `PROBE-IMPL1-A` match |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-2` | implemented | `3876624`; `test_the_termination_contract_boundary_and_gate_list_are_guarded`; `PROBE-IMPL2-A`/`-B`/`-C` and `PROBE-IMPL2-CONST-A` all match |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-3` | implemented | `2367f8e`; `NamedModelInReportsTests`, 3 tests; subject set 8 post-rule reports (7 clean + 1 recorded exception); `PROBE-B1`/`-B2`/`-B3` all match |
| `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-4` | implemented | this report; all five family maxima re-derived live; full gate block green including the Node block; `check` ok against `HEAD` and against `da9fb09` |

Fix level: inline (1 occurrence) for all four. IMPL-3's own Step-2 sweep found one occurrence of its
problem class (`grep -rn "named model" tests/*.py references/finding_guard.py` reaches only the prose
assertion), so no shared mechanism was extracted.

## Probe results

Every probe was **specified by the implementing agent and executed by the integrator**, never by its
own author — `CLAUDE.md` records that the one vacuous guard this repository shipped went out because
the bullet was checked off by the author instead of run. Each was validated with `--validate-only`
first, and the working tree was verified clean (`git status --porcelain` showing only the round's own
files) after every run. Commands are scoped to the module that owns the assertion, so each set
difference is against **that command's** baseline, which was green in every case.

| Probe | Card | Verdict | Reddened (set difference) |
|-------|------|---------|---------------------------|
| `PROBE-IMPL1-A` | `…-1108.md#IMPL-1` | match | `test_the_off_scale_effort_answer_is_named_and_never_folds_into_the_model` (ran=46) |
| `PROBE-IMPL2-A` | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=46) |
| `PROBE-IMPL2-B` | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=46) |
| `PROBE-IMPL2-C` | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=46) |
| `PROBE-IMPL2-CONST-A` | `…-1108.md#IMPL-2` | match | `test_the_termination_contract_boundary_and_gate_list_are_guarded` (ran=46) |
| `PROBE-B1` | `…-1108.md#IMPL-3` | match | `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_recorded_exception_still_names_a_live_defect` (ran=49) |
| `PROBE-B2` | `…-1108.md#IMPL-3` | match | `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_pre_rule_corpus_is_excluded_and_would_have_failed` (ran=49) |
| `PROBE-B3` | `…-1108.md#IMPL-3` | match | `test_every_post_rule_report_names_the_model_its_tier_resolved_to`, `test_the_recorded_exception_still_names_a_live_defect`, `test_the_pre_rule_corpus_is_excluded_and_would_have_failed` (ran=49) |

`PROBE-IMPL2-A`/`-B`/`-C` are three probes over one assertion, deliberately: they are the three
deletions `IV-01` measured as `PROBE-IV-D`/`-E`/`-F` at `green-control`, and each has now flipped to
a `match`. A single probe would have left two of the three sections unproven. `PROBE-IMPL2-CONST-A`
exists because of the integration finding below.

## Architectural changes

**A content-level contract assertion, the first in this repository.** `NamedModelInReportsTests`
reads what a committed implementation or verification report's `Reasoning tier applied` field
actually says. Every prior assertion here reads the *prose* of an instruction file or a *label*
across two templates. The three design choices that make it non-vacuous are the parts worth copying:

- the **subject set** is derived from `tracked_markdown_records()` narrowed by report-role name shape
  and by carrying an actual field bullet — never a literal list of report paths;
- the **boundary** is derived from Git, in two calls: the ancestor set of `cc3ca4d` (the commit that
  landed the rule) unioned with one `--diff-filter=A --name-only -z` log over `docs/impl-guides`.
  Per-path `git log` was measured at ~120 ms and rejected as a per-round cost that only grows;
- the **exception** for the one already-committed defect is *self-invalidating*:
  `test_the_recorded_exception_still_names_a_live_defect` fails the day that row becomes compliant or
  its file disappears, which is the staleness property `tools/skill_payload_budget.py` enforces for
  its own `TARGET_EXEMPTIONS`.

## Integration findings

**One defect found at integration, in this round's own output, and fixed inside the round.** IMPL-2
shipped with `TERMINATION_ELEMENT_KEYWORDS` iterated by the assertion. Replacing that tuple with an
empty tuple and re-running the module gave **46 tests, OK** — the keyword half was vacuous, and
trimming the constant would have removed coverage silently. This is `CLAUDE.md`'s "probe the
constants, not just the files" shape, reproduced in a round whose whole subject is guards that cannot
fail. It was caught because the integrator ran the constant mutation rather than reading the DoD
bullet, and it was repaired by a two-way correspondence between the constant and the numbered
subheadings the skill actually carries, so all three of trimming a keyword, adding an unrecorded
element, and deleting an element now fail. `PROBE-IMPL2-CONST-A` is the recorded evidence.

**A count in the source report is corrected, not contradicted.**
`docs/audits/operator-findings-20260804-1033.md` sweeps for the *phrase* "Reasoning tier applied" and
reads 17 reports = 8 pre-rule + 9 post-rule, of which 8 compliant and 1 defective. Reading the
**field** rather than the phrase gives 16 = 8 + 8 at this HEAD, because
`…-verify-report-20260803-2106.md` and `…-verify-report-20260803-2104.md` mention the phrase only in
prose — a DoD checklist item and a finding row — and carry no field at all. The compliant post-rule
set is therefore **7 at this HEAD** (the eighth field arrived with `…-1041.md` in `18fdad6`, after
the source report's measurement), plus the one recorded exception. Exactly one defective row exists
either way, so the finding's substance is untouched; only its arithmetic moves.

## Context budget

All five family maxima re-derived live with `invocation_bytes()` and re-recorded once, in
`tests/fixtures/skill-behaviour/context-budget.json`.

| Family | Max skill | Live | Recorded before | Δ | Ceiling | Headroom |
|---|---|---|---|---|---|---|
| review | `extended-code-review` | 55,684 B | 55,684 B | 0 | 56,000 | **316 B** |
| delivery | `start-impl` | 74,115 B | 73,641 B | **+474** | 78,000 | 3,885 B |
| experience | `conversion-review` | 110,564 B | 110,564 B | 0 | 117,000 | 6,436 B |
| design | `design-prototype` | 46,190 B | 46,190 B | 0 | 51,000 | 4,810 B |
| memory | `vault-review` | 57,531 B | 57,531 B | 0 | 59,000 | 1,469 B |

The `review` family **did not move**, as the guide's `## Boundary` required: no card in this round
edits `references/review-lifecycle.md`, so its 316 B of headroom is untouched and the ceiling gate
did not fire. The four unmoved families were re-derived rather than assumed unchanged. No ceiling was
raised; the delivery family's headroom falls from 4,359 B to 3,885 B and is still a real margin.

## Gate block

| Gate | Result |
|---|---|
| `unittest discover` | 285 tests, OK (baseline 280) |
| `finding_guard.py check --base HEAD` | ok (117 findings, 120 cards, 5 open) |
| `finding_guard.py check --base da9fb09` | ok — no committed artifact was rewritten during the round |
| `skill_payload_budget.py` | exit 0, one pre-existing exemption, none added |
| `ruff format --check` | 103 files already formatted |
| `ruff check` | All checks passed |
| `mypy` | no issues in 4 source files |
| `shellcheck --severity=error` | clean |
| Node: `npm audit` policy | accepted 0 advisory paths with 0 approved exceptions |
| Node: `npm run test` | 89 tests, 0 fail |
| Node: `npm run test:coverage` | receipt `status: passed` |
| Node: format + lint | Prettier clean, eslint clean |

## Warnings

- **`tests/test_lightweight_contract.py` is now 91,927 B**, up from 63,404 B at `da9fb09` — +45% in
  one round. Nothing caps it: `tools/skill_payload_budget.py` bounds `SKILL.md` files and
  `tests/test_skill_behaviour.py` bounds a skill's per-invocation payload, but no gate sees a test
  module. It is the single largest file an implementing agent must hold in context to change
  anything in this contract suite, and it measurably dominated Round 2's wall clock. This is a
  two-occurrence warning rather than a finding — `CLAUDE.md` at 27,834 B is the second — and it is
  recorded here rather than carded because no card in this guide owns it.
- `VENDOR_MODEL_NAMES` has one known blind spot recorded at its own definition: `sol` is absent
  because as a bare substring it matches "resolve", and a tier row is full of that word. A report
  resolving to that model would read as naming none. The new content guard inherits the blind spot by
  reusing the constant, which is the right trade — a second list would drift from the one the
  vendor-neutrality sweeps read.

## CLAUDE.md Changes Made

- `## Conventions`: one bullet for the off-scale operator answer — recorded verbatim, named as
  off-scale, effort resolved to the strongest available option with the degradation stated, model
  half named independently.
- `## Gotchas`: one entry for the content-level guard pattern, naming the three constants a future
  round could silently weaken (`TIER_ROW_EXCEPTIONS`, the three floors, `TIER_RULE_COMMIT`) and why
  the floors are floors rather than equalities.
- `## Current state`: no change. Version and counts are unchanged; the open backlog stays in the
  graph, as that section already says.

## Deviations from plan

1. **A Round 1 follow-up agent that the guide did not plan.** IMPL-2's DoD did not require the
   constant to be falsifiable; `CLAUDE.md`'s convention does. The integrator measured the vacuity,
   and a second `standard` agent hardened it inside Round 1 rather than carrying it to the next
   iteration as a new finding. Recorded as a deviation because it is extra work the plan did not
   authorize, not because it was optional.
2. **IMPL-4 ran in the orchestrating session rather than as a launched agent.** The card is
   measurement and reporting with no design decisions, and the orchestrator is the role that
   `start-impl` assigns integration and every commit to. Its tier is recorded above with both
   coordinates named.
3. **An adversarial verification of IMPL-3 was launched and then stopped by the operator.** It was
   not part of the plan; the integrator added it, and it was killed roughly ten minutes in on the
   operator's instruction that the round was taking too long. It was read-only, so nothing in the
   tree depended on it. The checks it was running were then run directly by the integrator instead:
   the subject set was printed and is 8 named reports (7 clean plus the exception), and the three
   revert probes were executed. This is recorded because the round is *weaker* than it would have
   been, not merely different — `/impl-verify` is the independent pass that still owes this card a
   verdict.

## Failed / skipped cards

None. `IV-02` and `IV-03` were excluded by the guide's `medium` severity filter, remain open in their
source report, and were never proposed for rejection.

## Version bump

**Not bumped — this is an operator gate and it is open.** `version.txt` and `CHANGELOG.md` were
untouched by every commit in this round (`c73fa8a`, `7171b08`, `3876624`, `2367f8e`, and the
integration commit carrying this report), which the guide's `## Boundary` required. The scope for the
operator's decision: one behavioural rule added to a shared reference (the off-scale branch), three
new contract assertions and one new test class, no interface change, no removal. On the repository's
own reading that is a patch bump, 5.10.0 → 5.10.1. The question is put in the round summary and this
report records no answer.

## Follow-up

- Run `/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md` in a fresh session.
- `/redo-code-review` is not indicated: no production code changed.

## Handoff
- Source: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`
- Scope: `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-1`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-2`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-3`, `docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md#IMPL-4`
- State: `implemented`
- Evidence: `commit 2367f8e plus this report's integration commit; Ran 285 tests OK (baseline 280); finding_guard check ok against both HEAD and the pre-round base da9fb09 (117 findings, 120 cards, 5 open); 8 probes specified by their implementing agents and executed by the integrator, all 8 match, tree restored byte-for-byte after each; all five family maxima re-derived live with invocation_bytes(); Node block green`
- Next: `/impl-verify docs/impl-guides/merged-review-v1-impl-guide-20260804-1108.md`
