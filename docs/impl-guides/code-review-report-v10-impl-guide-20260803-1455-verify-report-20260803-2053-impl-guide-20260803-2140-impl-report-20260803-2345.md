# Implementation Report — the decision-row closure path, and two refs that outlived their work

## Summary

- **Source guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md`
- **Source report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md`
- **Result commit:** uncommitted at the time of writing — this report is part of the round's own commit
- **Toolkit version:** 5.8.0
- **Runtime and workspace mode:** Claude Code. **Launch call: `Workflow`** — chosen because it
  carries a per-agent `effort` alongside a per-agent `model`; the session's other call (`Agent`)
  accepts `model` and `isolation` but no `effort`, so it would have collapsed the effort coordinate
  on every card. The turn carried an explicit user opt-in to multi-agent orchestration. **Workspace
  mode: shared working directory** — worktree isolation deliberately unused
  (`core.symlinks=false` materializes every `{skill}/references` symlink as a 13-byte file). The
  orchestrator made every commit; no agent committed, stashed, or checked out.
- **Reasoning tier applied:** every card resolved **both** coordinates per agent; effort is
  per-agent throughout, never inherited from the orchestrating session. Table copied from the
  integrator's own measurements, not re-derived:

  | Round | Cards | Tier | Model | Effort | Origin |
  |---|---|---|---|---|---|
  | A R1 | IMPL-1..4 | high | Opus 5 | `xhigh` | per-agent |
  | A R2 | IMPL-5 | high | Opus 5 | `xhigh` | per-agent |
  | A R3 | IMPL-6 | high | Opus 5 | `xhigh` | per-agent |
  | A R4 | IMPL-7, IMPL-8 | standard | Sonnet 5 | `xhigh` | per-agent |
  | **B R1** | **IMPL-1** | **high** | **Opus 5** | **`xhigh`** | **per-agent** |
  | **B R2** | **IMPL-2** | **standard** | **Sonnet 5** | **`xhigh`** | **per-agent** |
  | **B R3** | **IMPL-3** | **standard** | **Sonnet 5** | **`xhigh`** | **per-agent** |
  | audits | adversarial DoD reads (A full, A round-4, B full) | high | Opus 5 | `xhigh` | per-agent |

  `A` rows are the concurrent Guide A round
  (`docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140.md`), reported here
  because the two guides shared one integration and one probe ledger — see *Verification performed
  by the integrator* below; that guide's own implementation report details them.
  **IMPL-4 (round integration) has no dedicated row above.** Like Guide A's own round-integration
  card (its IMPL-9), it was not executed by a separately spawned agent — the launch table has no `B
  R4` entry, because running the gate block, executing the probes, and writing `CLAUDE.md` is
  integration work the orchestrating session did directly. That session ran at **Opus 5 / effort
  `max`** — a **live** value the operator stated directly this turn, never read from
  `~/.claude/settings.json`. This is a deviation from the guide's own Round 4 execution plan, which
  named a dedicated "Agent 4"; recorded under *Deviations from plan* below rather than left
  implicit. No tier degraded, no card resolved off-table, and no round kept a mixed bundle, so no
  uplift line is owed.
- **Agent bases:** every agent reported `HEAD` = `d68dbf6` throughout, matching; no mismatch to
  resolve.
- **Baseline tests:** 232 (the guide's own recorded baseline, at `d68dbf6`, before either guide
  started).
- **Final tests:** 247 (+15 total, on the shared tree both guides landed on) — reconfirmed this
  session with `python3 -m unittest discover -s tests -t .` → `Ran 247 tests ... OK`. Of the 15, **5
  are this guide's own additions**, all in `tests/test_finding_guard.py` (measured:
  `git diff -- tests/test_finding_guard.py | grep -F '+    def test_' | wc -l` → `5`); the remaining
  10 are Guide A's additions to `tests/test_lightweight_contract.py`, not this guide's to claim.
- **Branch coverage (changed files):** `references/finding_guard.py` 93% against the 82% floor,
  reconfirmed this session (`python3 -m coverage run --branch -m unittest discover -s tests -t .` +
  `coverage report --include='references/finding_guard.py' --fail-under=82`). `references/review-lifecycle.md`
  is prose, not a coverage subject.
- **Mutation score (changed files):** N/A — no mutation tool is configured in this repository.
- **Total cards:** 4 | ✅ 4 implemented | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none. IMPL-1 and IMPL-2 both touch
  `references/review-lifecycle.md` and were sequenced as two separate rounds rather than merged,
  because each argues a different direction (IMPL-1 tightens the checker; IMPL-2 softens the
  contract) and each has its own DoD and revert probe.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-1` | implemented | `_parse_decisions` refuses the section outside `docs/audits/`, naming the path, and leaves the finding open; `test_a_decision_section_outside_docs_audits_is_refused_by_path` and `test_a_refused_decision_section_leaves_its_finding_open` green; revert probe blast radius 2, exactly the two |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-2` | implemented | `Confirmed by` names the operator only, conversation identity relocated to the containing decision report; carve-out sentence added, mirroring `Revisit when`; `test_confirmed_by_states_its_own_carve_out` green; revert probe reddens it by name |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-3` | implemented | no source file changed, by design (Scope: `Files: none`); this report's own text is the deliverable — see the dedicated section below for the full provenance-gated measurement |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-4` | implemented | `CLAUDE.md` records the three facts; `review-lifecycle.md`'s +880 B delta confirmed inside `review`'s 2,801 B headroom; `CHANGELOG.md`/`version.txt` untouched; operator did not confirm the proposed rejection this session — `…-2026.md#IV-01` stays open by design |

Fix level: IMPL-1 inline (1 occ., a refusal added to the existing `_parse_decisions` parser);
IMPL-2 inline (1 occ., a contract-text rewrite); IMPL-3 not applicable (no code, no fix); IMPL-4 not
applicable (integration, no fix).

### IMPL-1 — Enforce the decision report's location instead of merely stating it

**Outcome:** implemented.

- `references/finding_guard.py`'s `_parse_decisions` now refuses a `## Finding decisions` section
  in any artifact whose path (relative to `--root`) does not start with `docs/audits/`. The refusal
  is an error on the artifact — the same channel every other lifecycle error uses, no new warning
  tier — naming the offending path, and it registers no decision: `analysis.decided` stays empty
  and the finding the misplaced row would have closed remains in `open`.
- Exact message, read from the shipped code: `## Finding decisions: an operator decision report
  lives under docs/audits/; {path} does not, so this section closes nothing — move it to a
  docs/audits/operator-decisions-*.md report`.
- Four new tests in `tests/test_finding_guard.py`:
  `test_a_decision_section_under_docs_audits_closes_its_finding` (the accepted half, on the same
  fixture the refusal reuses), `test_a_decision_section_outside_docs_audits_is_refused_by_path`
  (the refused half — asserts the exact error text and that `check` exits 1 naming the path),
  `test_a_refused_decision_section_leaves_its_finding_open` (the refusal is not a silent no-op —
  the finding stays open), and `test_a_quoted_decision_section_outside_docs_audits_is_not_refused`
  (the location check reads fence-stripped lines like every other rule, so the contract's own
  worked example, quoted inside a guide, stays clean).
- `references/review-lifecycle.md:74-78` now reads "Rows live under exactly this heading in a
  `docs/audits/` report; the checker refuses the section elsewhere" — the location moved from a
  stated convention to a checked one, matching DoD bullet 4.
- Measured count of artifacts carrying the section on the committed corpus: exactly one,
  `docs/audits/operator-decisions-20260803-1512.md`, already in the right place — zero blast radius
  on the committed corpus, exactly as the guide's Context predicted.
- **Revert probe**, executed by the integrator and recorded with its exact reddened set
  (`PROBE-IMPL-1-EXEC`): reverting the path check reddens exactly
  `test_a_decision_section_outside_docs_audits_is_refused_by_path` and
  `test_a_refused_decision_section_leaves_its_finding_open` — one test per half, the blast radius of
  2 the DoD demanded ("a one-test blast radius here means one half is untested").
- Branch coverage of `references/finding_guard.py`: 93% against the 82% floor (reconfirmed this
  session). Full suite 247/247; `ruff format --check .`, `ruff check .`, and `mypy` all green
  (reconfirmed this session).

**Deviation, recorded honestly:** the executing agent's own two hand-drafted revert-probe payloads
— `PROBE-IMPL-1` and `PROBE-IMPL-1-location-check-revert` — were **not executable as specified**.
One carried a trailing prose paragraph inside its payload; the other described code the agent had
since revised (it named `test_refuses_a_decision_table_outside_docs_audits` and
`test_a_refused_decision_table_leaves_its_finding_open`, method names that do not exist in the
shipped file — the real names are `test_a_decision_section_outside_docs_audits_is_refused_by_path`
and `test_a_refused_decision_section_leaves_its_finding_open`). The integrator reconstructed the
probe verbatim from the shipped file as `PROBE-IMPL-1-EXEC`, which matched the DoD's blast-radius
requirement exactly. See *Deviations from plan*.

### IMPL-2 — `Confirmed by` stops claiming an enforcement it never had

**Outcome:** implemented.

- `references/review-lifecycle.md:91-95` rewritten: `Confirmed by` names the operator; the
  conversation identity is the containing minute-stamped decision report itself — unique per round,
  immutable, already the artifact `impl-guide/SKILL.md:78-79` mandates for a confirmed row — so the
  cell need not restate it. A decision confirmed outside a report-producing session is admissible on
  the bar `## Expected effects` already sets: reproducibility, not automation.
- The carve-out sentence is present in the same register `Revisit when` already carries: "No
  checker reads this cell's content, so that rule is yours, like `Revisit when` below — it only
  enforces that the cell is filled."
- The blanket "The checker enforces every rule above" claim is replaced by an accurate split: the
  checker enforces the location, the ref shape, the five-cell and `rejected`-vocabulary presence,
  and the no-override-of-a-planned-card rule; it never reads what a filled cell says, so
  `Confirmed by` naming the operator and `Revisit when` naming a fact rather than a date are both
  the author's rule, not the checker's.
- `_parse_decisions`' field-presence check is unchanged — confirmed by reading the diff; the only
  code change in this round's scope is IMPL-1's location refusal.
- New test `test_confirmed_by_states_its_own_carve_out` asserts the carve-out sentence's exact text
  is present in `review-lifecycle.md`.
- All five shipped decision rows re-read against the rewritten rule **without being edited**: all
  five rows in `docs/audits/operator-decisions-20260803-1512.md` read `Mateusz Koślacz, 2026-08-03`
  in the `Confirmed by` cell — "names the operator" is satisfied with no change needed, verified by
  reading the file (untouched in this round's diff).
- **Revert probe** (`PROBE-IMPL-2-1`): deleting the carve-out sentence reddens
  `test_confirmed_by_states_its_own_carve_out` by name — **MATCH**.
- `references/review-lifecycle.md`'s net delta: measured this session at **+880 B**
  (`git show HEAD:references/review-lifecycle.md | wc -c` → 10,024 B;
  `wc -c < references/review-lifecycle.md` on the working tree → 10,904 B), against `review`'s
  2,801 B headroom — inside it. See IMPL-4 for the round-wide confirmation of this figure.
- Full suite green; ruff and mypy green (reconfirmed this session).

### IMPL-3 — Bind IV-04 to the verification that discharged it

**Outcome:** implemented. **This card wrote no source file — that is the correct outcome, not an
omission.** Its Scope reads `Files: none. This card writes only its own implementation-report
entry`, and the deliverable is a graph edge (this card's own `**Source:**` line, once this report
is committed) plus one re-runnable measurement, so a later verifier re-derives the closure instead
of trusting it. Writing code here would have been off-scope; the discipline this card exists to
model is precisely that a closure can be legal without a diff.

**Provenance gate, reproduced independently this session (not taken from the guide or the
measurements file):**

- `git merge-base --is-ancestor cbe1808 HEAD` exits 0 — the three verify reports predate this
  round. Stronger, per the card's own edge case: `git log --oneline --diff-filter=A --name-only
  cbe1808 -1` shows all three verify reports were **added exactly at `cbe1808`** — they are that
  commit's own diff, not merely reachable from it:
  ```
  cbe1808 docs: independent verification of the 1441, 1449 and 1455 rounds [IV-01..IV-07]
  docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441-verify-report-20260803-2106.md
  docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449-verify-report-20260803-2104.md
  docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md
  ```

- **The closure differential does NOT reproduce set-exactly on the live tree, and this is reported
  rather than adjusted, per the card's own edge case.** Deleting the three verify reports from a
  copy of the live working tree orphans `**Source:**` citations in the two 2140 guides (both cite
  `IV-01`/`IV-02`/`IV-04` of these reports as `Source`), so `finding_guard.py open` prints **no
  open-set table** and instead exits **1** with **8** `missing source finding` errors — reproduced
  this session on a scratch copy of the dirty working tree with the three files removed:
  ```
  ERROR: ...-2140.md#IMPL-1: missing source finding ...-2053.md#IV-01
  ERROR: ...-2140.md#IMPL-2: missing source finding ...-2053.md#IV-02
  ERROR: ...-2140.md#IMPL-4: missing source finding ...-2053.md#IV-01
  ERROR: operator-findings-...-2140.md#IMPL-5: missing source finding ...-2104.md#IV-01
  ERROR: operator-findings-...-2140.md#IMPL-6: missing source finding ...-2106.md#IV-01
  ERROR: operator-findings-...-2140.md#IMPL-6: missing source finding ...-2104.md#IV-02
  ERROR: operator-findings-...-2140.md#IMPL-7: missing source finding ...-2106.md#IV-02
  ERROR: operator-findings-...-2140.md#IMPL-8: missing source finding ...-2104.md#IV-03
  ```
  (exit code 1, confirmed separately from the error text). This is the graph's own growth
  overtaking the DoD's premise, not a measurement error: the two 2140 guides did not exist when the
  card's expected six-ref differential was written.

  Against a **pristine `git archive cbe1808` checkout** — built and diffed independently this
  session, not reused from any prior artifact — it reproduces **exactly** the predicted result.
  With the three reports present: `open findings: 9 / 98`, all nine rows `unplanned` (no guide
  addresses any of them at that base commit). With the three reports removed from a copy of that
  same archive: `open findings: 8 / 91`. The refs that stop being open when the reports are added
  (i.e., the reports' own closure work) are **exactly six**: `OP-01` and `OP-02` of
  `docs/audits/operator-findings-20260803-1435.md` and of `-1440.md`, plus `OP-01` of `-1448.md` and
  of `-1454.md` — verified by set difference
  (`comm -23` of the sorted ref lists from the two `open` runs), not by eyeballing the tables. The
  two refs that remain open in both variants are `…-1721.md#IV-04` itself and
  `…-2026.md#IV-01`, unaffected either way — consistent with 9 − 6 (closed) + 7 (the reports' own
  newly-emitted `IV-01..IV-07` findings, which do not exist as findings at all in the
  without-reports corpus and so are not part of the *closure* differential) = the observed counts.
  This matches the guide's predicted six refs exactly, and matches the integrator's own saved
  `with.txt`/`without.txt` in the round's scratch measurements byte-for-byte.

  **The DoD's premise held when written and was overtaken by the graph's own growth.** Say it in
  those terms: the six-ref prediction is correct against the base commit the card's provenance gate
  points at; it is not reproducible against the live tree, because the live tree now contains
  artifacts (the two 2140 guides) that the base commit's corpus did not, and those artifacts cite
  the three reports as `Source` — removing the reports breaks those citations before `open` can
  even print a table.

- **Card coverage recorded:** the three guides' card sets — `{IMPL-28..31}` (the 1441 guide),
  `{IMPL-32}` (the 1449 guide), `{IMPL-33..35}` (the 1455 guide) — equal the three reports'
  verification key sets exactly, eight cards, **one `verified` row each, no gaps and no strays**.
  Reproduced this session by grepping each report's `## Card verification` table for its
  `#IMPL-nn` rows and confirming every value is `verified`.

- `python3 references/finding_guard.py open --root .` no longer lists `…-1721.md#IV-04` once this
  report exists: `_open_findings`'s derivation (`references/finding_guard.py:961-968`) moves a
  finding from `not attempted` to `not verified` the moment any active artifact's `## Card results`
  records an outcome for a card that cites it as `Source` — this report's `## Card results` row for
  IMPL-3 is exactly that trigger. Confirmed on the live tree before this file existed: `open` showed
  `…-1721.md#IV-04` as `not attempted`, evidenced only by the guide's own card
  (`…-2140.md#IMPL-3`); it is not, and has never been, listed as fully resolved.

- **The card's DoD bullet 4 is imprecise, and this must be said plainly rather than left
  implicit.** The bullet reads "`finding_guard.py open --root .` no longer lists `…-1721.md#IV-04`"
  — but the mechanism this card triggers moves the finding to **`not verified`**, not off the open
  list entirely. An implementation report alone can never make a finding disappear from `open`;
  only `verified` in `## Card verification` (or a decision row, which does not apply here) does
  that. **Full closure requires a later, independent `/impl-verify` run recording all four of this
  guide's cards — IMPL-1 through IMPL-4 — as `verified`.** That is consistent with "only
  verification may say resolved," the toolkit's own rule, but it is stricter than the DoD bullet's
  literal wording implies. **`…-1721.md#IV-04` therefore remains open after this round — by
  mechanism, not by omission.** It moves from `not attempted` to `not verified` the moment this
  report is committed, and stays there until a fresh verification session closes it.

- **"One fresh session each" was met as three role-separated agents in one working directory** —
  the repository's sanctioned variant, and each of the three verify reports attests it in its own
  text. **No artifact can observe session identity**, so this is recorded here as **attestation, not
  measurement** — the same distinction the card's own edge case demands. Nothing stronger than "each
  report says so" is claimed.

- The three verifiers specified probes and the integrator executed twelve serially, recorded under
  an ad-hoc `## Integrator probe execution` heading that appears in no skill template
  (confirmed: `grep -rn '## Integrator probe execution' --include=SKILL.md . references/` returns
  no match). Noted here, per the card's edge case, and left unfixed — a separate operator finding
  (`docs/audits/operator-findings-20260803-2345.md#OP-01`, untracked, out of this guide's scope) now
  proposes formalizing exactly this gap.

## Architectural changes

- **The decision-row location check** (IMPL-1) is not a new mechanism — it is a refusal added
  inside the existing `_parse_decisions` parser, following the pattern `_silent_downgrades` already
  established in this file: refuse and explain, in the same docstring, in the same error channel.
  No registry, event log, sidecar, or new closure vocabulary was added.
- **The `Confirmed by` rewrite** (IMPL-2) is a contract-text change only; `_parse_decisions`' field
  check is untouched beyond IMPL-1's location refusal, and no new checker behaviour was introduced
  for this rule — deliberately, since tightening it was the rejected direction.
- **IMPL-3 introduces no mechanism.** Its only artifact is this report's own `## Card results` row
  and `**Source:**` binding — the lifecycle's existing vocabulary, used exactly as documented, with
  no new field or heading.

## Warnings

- **Two of Guide B's own three hand-drafted revert-probe payloads were not executable as
  specified** (IMPL-1). Both failures were intrinsic to the payload, not to the invariant under
  test — a stray prose paragraph in one, stale method names in the other. This is now a second,
  independent instance of the gap `docs/audits/operator-findings-20260803-2345.md#OP-01` names:
  nothing validates a probe's payload against the live artifact before someone tries to run it by
  hand.
- **`references/review-lifecycle.md`'s headroom is closer to noise than budget after this round.**
  `review`'s ceiling is 56,000 B against a measured 54,079 B (1,921 B headroom, per the integrator's
  live measurement) — this guide's own file grew 880 B and stayed inside the family's 2,801 B
  headroom figure specifically, but the family's *overall* headroom is materially tighter than that
  single number suggests. Not this guide's ceiling to re-float (`context-budget.json` is Guide A's
  file); flagged here so a future round sizing another addition to this same file does not assume
  2,801 B is still available in full.

## CLAUDE.md Changes Made

This guide's Boundary states this guide owns `CLAUDE.md` during the rounds (Guide A defers its
writes to the shared post-impl commit). At the time of writing, `CLAUDE.md` in the working tree
carries content from both guides, added at this closing/integration point. This guide's own
content, quoted for the record:

- Under `## Current state`: a new bullet stating `Confirmed by` on a decision row names the
  operator only, that the conversation identity is the containing minute-stamped decision report,
  and the checker/author enforcement split (location, ref shape, five-cell/vocabulary presence, and
  the no-override rule are checked; `Confirmed by` and `Revisit when` content are the author's).
- Under `## Gotchas`: a new bullet stating the `## Finding decisions` heading location is now
  checked, not merely stated — `_parse_decisions` refuses the section outright outside
  `docs/audits/`, names the offending path, and leaves the finding open — with the measured
  before-the-fix fact (an identical table under `docs/impl-guides/` closed its finding and `check`
  exited 0, byte-for-byte the same as the correct location).

Guide A's own `CLAUDE.md` content (the launch-call-as-tier-lever bullet, the escalation-reason
narrowing, the failure-escalation ladder, the live-effort-value gotcha, and the "Five times now"
vacuous-guard extension) is interleaved in the same file and is not this report's to detail — see
that guide's own implementation report.

## Deviations from plan

- **IMPL-3 wrote no source file, as its own Scope required.** Restated here because a report that
  shows zero diff for a card can look like a shortfall at a glance: the card's Scope is `Files:
  none`, and the provenance gate is what makes that legal — the executor must not manufacture
  evidence a source change would only obscure.
- **IMPL-4 (round integration) was executed directly by the orchestrating/integrating session**,
  not by a separately spawned "Agent 4" as the guide's own execution plan named it. The reasoning-tier
  table has no `B R4` row for this reason, mirroring exactly how Guide A's own round-integration
  card (its IMPL-9) was handled.
- **The card's DoD bullet 4 is imprecise** (see the dedicated IMPL-3 section above): it reads as if
  this report alone removes `…-1721.md#IV-04` from `open`, when the mechanism actually available to
  an implementation report only moves it from `not attempted` to `not verified`. Recorded as a
  defect of the DoD's wording, not of the work.
- **The closure differential does not reproduce set-exactly on the live tree** (see the dedicated
  IMPL-3 section above) — reported per the card's own instruction to report rather than adjust.
- **Two of the three Guide B probe drafts for IMPL-1 were not executable as specified** (trailing
  prose in one payload; stale method names describing since-revised code in the other). The
  integrator reconstructed a working probe verbatim from the shipped file (`PROBE-IMPL-1-EXEC`),
  which matched the DoD's blast-radius requirement exactly.
- **Three of nine agent calls in this round returned a `Stage 2 classifier error`** and were
  re-run successfully: Guide B's IMPL-3 agent and the Guide B adversarial-audit agent were two of
  the three (the third belongs to Guide A). The block leaves no trace in the workflow journal or
  the agent transcript, only in the run summary. Recorded here as this guide's own execution
  mechanics; Guide A's report records the same fact for its own affected round.

## Failed / skipped cards

None. All four cards implemented.

## Follow-up

- **Run `/impl-verify` on this guide in a fresh session.** This is the only remaining path to move
  `…-1721.md#IV-04` from `not verified` to `verified` (full closure) and to independently verify
  IMPL-1 through IMPL-4 themselves.
- Guide A lands concurrently on the same tree; one `chore: bump [post-impl]` commit follows both,
  made by the orchestrator, per this guide's Boundary.
- **The proposed rejection of `…-2026.md#IV-01` was not confirmed this session.** No
  `docs/audits/operator-decisions-*.md` file was newly written — only the pre-existing
  `operator-decisions-20260803-1512.md` exists. Per the guide's own instruction, this executor
  never writes a decision row unprompted. `…-2026.md#IV-01` therefore **remains open by design**;
  `finding_guard.py open` continues to list it. If the operator later confirms it, the new report
  goes under `docs/audits/` and is legal under IMPL-1's now-enforced location rule either way.
- Note: `docs/audits/operator-findings-20260803-2345.md` (untracked at the time of writing) raises
  `OP-01` on formalizing the probe-execution mechanism itself, partly evidenced by this guide's own
  two unexecutable probe drafts. It is out of this guide's scope and untouched by any card here.

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4}`
- State: `implemented`
- Evidence: `uncommitted; 247/247 Python tests (python3 -m unittest discover -s tests -t .); references/finding_guard.py branch coverage 93% against floor 82; ruff format --check . and ruff check . green; mypy green; references/review-lifecycle.md +880 B (10,024 B -> 10,904 B) inside review's 2,801 B headroom; CHANGELOG.md and version.txt untouched; python3 references/finding_guard.py check --root . --base HEAD result recorded separately after this file was written; the closure differential for IV-04 reproduces exactly the six predicted refs against a pristine git archive cbe1808 (9/98 -> 8/91) and does not reproduce set-exactly on the live tree (8 missing-source-finding errors, exit 1) — reported per the card's edge case; …-1721.md#IV-04 moves not attempted -> not verified on this report's commit and stays open; …-2026.md#IV-01 remains open, not confirmed this session`
- Next: `/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md`
