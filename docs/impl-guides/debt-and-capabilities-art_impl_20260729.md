# Implementation Report — three guides of 2026-07-29

# Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_v5p_findings_plan_20260729` at `sha256:2165e01c…` (run `run_v5p_findings_plan_20260729_r2`); guide cases `case_2b2500b718c6d3c90f70ab52`, `case_37e0b5cce794ca5901964b22`, `case_7c7c1489131de208f998f70c`, `case_c25f6650f2b5f0a740705e2a`; outstanding after this run: all four, `open` pending `/impl-verify`
- **Guide:** `art_pcp_findings_plan_20260729` at `sha256:cd74c405…` (run `run_pcp_findings_plan_20260729`); guide cases `case_f2fd8b33bf4217d8309b2f49`; outstanding: that one, `open` pending `/impl-verify`
- **Guide:** `art_fg_plan_20260729` at `sha256:0047d795…` (run `run_fg_plan_20260729`); guide cases `case_209592ede3e31d0c4827f112`, `case_58608dce44ce7d9fb91eb791`, `case_9359c4de19aa596ad50f9c73`; outstanding: all three, `open` pending `/impl-verify`
- **Graph frontier:** `evt_fgb_integration`
- **Attempts:** one entry per attempt, in the order they were opened:
  - **Attempt:** `attempt_v5pf_a_report_mechanics`; attempt cases `case_2b2500b718c6d3c90f70ab52`, `case_c25f6650f2b5f0a740705e2a`; hypothesis `hyp_9e858b020b1f480b` (`sha256:9e858b02…`); root cause `sha256:89207411…`
    **Base / expected / result refs:** base = expected = `sha256:c79ce43e…`; result `sha256:92f51674…`
    **Work state:** `implemented`; **integration state:** cherry-picked
    **Route change:** *"ROUTE CHANGE from the recorded hypothesis: IMPL-1's card premised the diff on the report's own `Base / expected / result refs` line; `create_snapshot` in lineage/snapshot.py always sets head = content_digest, so no ref set on this ledger is git-diffable at all — not an edge case — and that premise was refuted. The shipped rule derives the column from the run's own git bookkeeping (the per-round declared base and `git rev-parse HEAD`) instead, and states the ref-set digests are unusable for a diff."*
  - **Attempt:** `attempt_v5pf_b_ledger_clock`; attempt cases `case_7c7c1489131de208f998f70c`; hypothesis `hyp_e73982392350b366` (`sha256:e7398239…`); root cause `sha256:f27a295e…`
    **Base / expected / result refs:** base = expected = `sha256:c79ce43e…`; result `sha256:92f51674…`
    **Work state:** `implemented`; **integration state:** cherry-picked
    **Route change:** *"ROUTE CHANGE from the recorded hypothesis: the hypothesis said refuse a stamp ahead of the writing host's clock, and the card asserted the documented recovery (restate the parent's stamp) would pass unchanged. Measured false — restating a two-hour-ahead parent is two hours ahead of the host by definition, and a bare host-clock comparison broke all four IngressRecordedAtEscapeTests plus two more. The shipped ceiling is max(utc_now() + tolerance, latest parent instant): an event may inherit a future stamp but never widen one."*
  - **Attempt:** `attempt_v5pf_c_release_tag`; attempt cases `case_37e0b5cce794ca5901964b22`; hypothesis `hyp_27053e415755d109` (`sha256:27053e41…`); root cause `sha256:3fd35dc9…`
    **Base / expected / result refs:** base = expected = `sha256:c79ce43e…`; result `sha256:92f51674…`
    **Work state:** `implemented`; **integration state:** cherry-picked
    **Route change:** none — the shipped strategy is the recorded hypothesis.
  - **Attempt:** `attempt_pcpf_a_route_change`; attempt cases `case_f2fd8b33bf4217d8309b2f49`; hypothesis `hyp_66c79f2b32576db5` (`sha256:66c79f2b…`); root cause `sha256:3a4d8fb7…`
    **Base / expected / result refs:** base = expected = `sha256:92f51674…`; result `sha256:5e7a9164…`
    **Work state:** `implemented`; **integration state:** cherry-picked
    **Route change:** none — the recorded hypothesis shipped. One card premise was corrected in passing: the `evidence` free text is stored by nothing in `lineage/` (only `evidence_digest` is persisted), so the rule needed a reprint site as well as a requirement.
  - **Attempt:** `attempt_fg_a_unadmitted_census`; attempt cases `case_209592ede3e31d0c4827f112`, `case_9359c4de19aa596ad50f9c73`; hypothesis `hyp_f7c57fdc8aafe109` (`sha256:f7c57fdc…`); **approach** `sha256:5ab3d3f1…` (capability cases carry `approach_digest`, not `root_cause_digest`)
    **Base / expected / result refs:** base = expected = `sha256:5e7a9164…`; result `sha256:5886b955…`
    **Work state:** `implemented`; **integration state:** cherry-picked
    **Route change:** *"ROUTE CHANGE from the recorded hypothesis: the hypothesis said extend the existing per-artifact document read rather than add a second walker, and that shipped for the walk. Its stated mechanism did not: the card's join is on graph.observations, which holds no producer_key at all — measured, all 216 observations carry exactly artifact_id, run_id, case_id, status, ref_set — so the join was built on graph.review_projections, keyed (artifact_id, producer_key), 120 entries across 16 of 77 artifacts. The card's stated join would have reported every row of every artifact unadmitted forever."*
  - **Attempt:** `attempt_fg_b_automatic_admission`; attempt cases `case_58608dce44ce7d9fb91eb791`; hypothesis `hyp_e11ca6716708415e` (`sha256:e11ca671…`); **approach** `sha256:80271ade…`
    **Base / expected / result refs:** base = expected = `sha256:5886b955…`; result `sha256:2e4e33dc…`
    **Work state:** `implemented`; **integration state:** cherry-picked
    **Route change:** none in direction — widening who may admit shipped; admitting inside `register-artifact` was rejected and recorded in the contract and beside `run_ingest_findings`.
- **Integrations:** one entry per `integration_recorded` that bound an attempt, in the order they were appended:
  - **Integration:** `evt_v5pf_integration`; operation `cherry_pick`
    **Heads:** `sha256:c79ce43e…` → `sha256:92f51674…`
    **Attempts bound:** `attempt_v5pf_a_report_mechanics`, `attempt_v5pf_b_ledger_clock`, `attempt_v5pf_c_release_tag`; **cases:** the exact 4-case union of those scopes
    **Integration proof:** `run_v5pf_integration_20260729` / `artifact_v5pf_integration_20260729` at `sha256:dcbe9d77…`
  - **Integration:** `evt_pcpf_integration`; operation `cherry_pick`
    **Heads:** `sha256:92f51674…` → `sha256:5e7a9164…`
    **Attempts bound:** `attempt_pcpf_a_route_change`; **cases:** `case_f2fd8b33bf4217d8309b2f49`
    **Integration proof:** `run_pcpf_integration_20260729` / `artifact_pcpf_integration_20260729` at `sha256:e3be9b5b…`
  - **Integration:** `evt_fga_integration`; operation `cherry_pick`
    **Heads:** `sha256:5e7a9164…` → `sha256:5886b955…`
    **Attempts bound:** `attempt_fg_a_unadmitted_census`; **cases:** `case_209592ede3e31d0c4827f112`, `case_9359c4de19aa596ad50f9c73`
    **Integration proof:** `run_fga_integration_20260729` / `artifact_fga_integration_20260729` at `sha256:18077809…`
  - **Integration:** `evt_fgb_integration`; operation `cherry_pick`
    **Heads:** `sha256:5886b955…` → `sha256:2e4e33dc…`
    **Attempts bound:** `attempt_fg_b_automatic_admission`; **cases:** `case_58608dce44ce7d9fb91eb791`
    **Integration proof:** `run_fgb_integration_20260729` / `artifact_fgb_integration_20260729` at `sha256:3935c62f…`
- **Movement records:** one entry:
  - **Movement:** `evt_headmove_20260729`; **heads:** `sha256:60c004f5…` → `sha256:c79ce43e…`; `attempt_ids` and `case_ids` both empty
    **Reason:** the 2026-07-29 planning session wrote `CLAUDE.md` and `docs/pipeline-notes.md` after the proposal ingress snapshot; documentation only, claims no repair; **receipt:** `artifact_headmove_20260729` at `sha256:42dc43aa…`
- **Evidence/release boundary:** unverified; merged to local `main` but **not pushed** and not deployed; never infer live state.

## Semantic retrieval
- **Semantic summary:** Executed three immutable guides in four sequential rounds — five process defects from the 2026-07-28 verification round and three capability items putting findings on the lineage graph — landing a findings-table parser and unadmitted-findings census on every `lint`, `ingest-findings --artifact-file` so a producing run admits its own rows, a `**(record-required)**` DoD marker, a route-change provenance rule, a release-tag gate and a writer-clock ceiling on `recorded_at`; 590 → 687 tests, coverage 77.5% → 78.5%, released 1.25.0, all eight cases `implemented`/`unverified` and merged to local `main` only.
- **Delivery state:** implemented. Not verified, not pushed, not deployed.
- **Provenance:** guides `art_v5p_findings_plan_20260729` / `art_pcp_findings_plan_20260729` / `art_fg_plan_20260729` at the digests above; changes `28088cc..b1a618d` on `main`; verification `python3 -m unittest discover -s tests -t .` → 687 OK, `ruff` → All checks passed, `mypy` → 14 source files clean, `coverage report` → TOTAL 78.5% against `fail_under=73`, `./install.sh` → 34 links, `lineage-v4.py lint --root .` → `complete`.
- **Live/deployment boundary:** merged to local `main`, not pushed, not deployed.
- **Retrieval terms:** unadmitted findings census; ingest-findings artifact-file; record-required DoD marker; writer clock ceiling recorded_at; route change provenance; release tag gate; card premise false at base

## Summary
- **Source guides:** [verify-round-debt](verify-round-debt-art_v5p_findings_plan_20260729.md), [attempt-hypothesis-provenance](attempt-hypothesis-provenance-art_pcp_findings_plan_20260729.md), [findings-graph-plan](findings-graph-plan-art_fg_plan_20260729.md)
- **Source reports:** [v5-process-verify](v5-process-verify-art_pd_v5p_verify_20260728.md), [pc-process-verify](pc-process-verify-art_pd_pcp_verify_20260728.md), [findings-on-graph proposal](findings-on-graph-art_findings_graph_proposal_20260729.md)
- **Toolkit version:** 1.25.0
- **Baseline tests:** 590 (exit 0, 15.1 s)
- **Final tests:** 687 (+97), 1 pre-existing skip
- **Branch coverage (changed files):** TOTAL 78.5% (baseline 77.5%); `findings_table.py` 100.0%, `linter.py` 97.5%, `cli.py` 92.3%, `model.py` 81.7%
- **Mutation score (changed files):** N/A — quality tier 2, no mutation tooling. 51 hand mutation probes were run across the four rounds; 50 caught on the first attempt, one initially vacuous and one a setup error, both diagnosed and re-run.
- **Total cards:** 8 | ✅ 8 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — no two cards shared a root cause; the shared-root-cause scan found the eight distinct.

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| v5p-1 | Derive the report's file list from the diff | ✅ | Files-changed column produced from card scope, never compared against the run's evidence | inline (1 occ.) | `start-impl/SKILL.md` | 10 | Route change: ref sets are never git-diffable |
| v5p-2 | Mark a DoD bullet whose deliverable is a record | ✅ | A bullet asking for a record is checked by nothing | inline (2 occ.) | `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `tests/test_lineage_v4_routing_contract.py` | 12 | `**(record-required)**`, pinned both directions |
| v5p-3 | Catch a future-stamped `recorded_at` where it is written | ✅ | `recorded_at` validated against parents, never against the writer's own clock | inline (2 occ.) + source inventory | `lineage/model.py`, `tests/test_lineage_v4_hardening.py` | 10 | Route change: ceiling is `max(host+tol, parent)` |
| v5p-4 | Gate the release tag against `version.txt` | ✅ | 4-step release procedure, only 3 steps checked | inline (1 occ.) | `tests/test_claude_md_enumerations.py` | 5 | Caught its own release in progress |
| pcp-1 | Record a route change in the attempt's own evidence | ✅ | Hypothesis fixed at `attempt_started`; nothing records that work went another way | inline (1 occ.) | `start-impl/SKILL.md`, `references/lineage-v4.md`, `tests/test_lineage_v4_attempt_verify_reconcile.py` | 5 | Schema field rejected, reason recorded |
| fg-1 | Parse a findings table and compare it to the graph | ✅ | Admission scheme fixed in the contract, implemented nowhere | shared mechanism (new module) | `lineage/findings_table.py` (new), `lineage/linter.py`, `tests/test_lineage_v4_hardening.py` | 20 | Route change: join is `review_projections` |
| fg-2 | Make the report reach the finding without knowing its file | ✅ | (same seam) | inline | `lineage/linter.py`, `tests/test_lineage_v4_hardening.py` | 5 | `problem` text excluded, measured |
| fg-3 | Admit findings without a remembered step | ✅ | `ingest-findings` could open cases but never read one | inline (1 occ.) | `lineage/cli.py`, `references/lineage-v4.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `tests/test_lineage_v4_validation.py` | 30 | Also repaired 2 code/contract divergences |

**Files changed by the round, claimed by no card:** `CHANGELOG.md`, `version.txt`
(the release step), `CLAUDE.md` (cross-file text from three workstreams plus the
mandatory post-implementation update — v5p-4 owned this file and deliberately did
not edit it, see Deviations), `docs/pipeline-notes.md` (the overflow target the
`CLAUDE.md` byte cap forced twice), and the four
`docs/impl-guides/*_integration_20260729.md` receipts.

Derived with `git diff 28088ccf51178b791b43e5688352d51b49ea78dc..b1a618d2c5a43a9884bc292075b0094c0ecc7415 --name-only -- . ':!.review-lineage'`,
which is the rule v5p-1 added during this same run. Two earlier commits precede
that base and are this run's own inputs rather than its work: `036e86f` committed
the planning session's already-existing output so worktree agents could see it,
and `28088cc` recorded the out-of-pipeline head move and created the missing
`v1.24.0` tag.

## Architectural changes

- **`lineage/findings_table.py`** — a new module at the bottom of the layering
  (imports nothing from `lineage`), giving the repository its first executable
  definition of how a `## Findings` table is read. The contract had fixed the
  producer key and the four fingerprinted columns; every key, fingerprint and
  title had previously been transcribed by hand into an ingress request. The
  detector and the admitter now share it, which is what makes "a row the detector
  reports is the row the admitter admits" true by construction.
- **`lint` gained a second census.** `unadmitted_findings` partitions every
  registered artifact across seven buckets and sums to the artifact count, beside
  the existing `document_integrity`. It is a warning, never an error: an
  unadmitted finding is a fact about work in progress, not a defect in the ledger.
- **The writer clock became a validated input.** `recorded_at` is now checked
  against the writing host at both write sites, with a ceiling that lets an event
  inherit a future stamp but never widen one — which is what keeps the documented
  parent-restatement recovery working.
- **A third DoD marker.** `**(record-required)**` joins `**(orchestrator-only)**`
  and `**(orchestrator-confirms)**`. The first two move *who* satisfies an item;
  this one moves *what counts as* satisfying it.

## Warnings

- **`start-impl/SKILL.md` is 93,219 bytes against the 88,000-byte general cap** in
  `references/skill-byte-budget.md`, under a named exemption whose own text says
  the next round adding a procedure step "should expect to argue the split rather
  than absorb it". Two rounds have now added steps without arguing it. Recorded as
  finding 6 rather than acted on, because the reference says the split must be its
  own measured round.
- **`CLAUDE.md` has 577 bytes of headroom** after this round's consolidation. It
  crossed the cap twice during the run. Finding 4.
- **`references/lineage-v4.md` is 114,521 bytes**, up 9,633 this round. Not under
  a cap, but the same growth pattern.

## CLAUDE.md Changes Made

- **Known Issues** re-derived from `project-cases` over all 105 cases: 93
  `verified_resolved`, 12 `open`, of which eight now carry one `implemented`
  attempt each and four are the unplanned prototype-loop capabilities. Added the
  explicit reminder that `implemented` is not resolved.
- **Current State** — the `lineage/` module bullet gained `findings_table.py`
  (13 → 14 files, coverage 78.3%); the provenance-writer sentence was **stale in
  both numbers** (it said six event types and named five writers; the code has
  eight and six) and is now stated against `PROVENANCE_EVENT_WRITERS` with a test
  deriving the contract table from it; the `ingest-findings --artifact-file`
  capability and the rejected route are named.
- **Key Conventions** — three entries added: the `**(record-required)**` marker,
  the false-premise gotcha extended from two instances to five with this round's
  three, and "a DoD's predicted value can be wrong while the capability is right".
- **Byte-cap consolidation** — four skill bullets in Current State collapsed into
  one pointer, and three context-flow bullets moved to `docs/pipeline-notes.md`,
  along with the measured detail behind two gotchas. 39,423 bytes, 577 free.

## Deviations from plan

- **v5p-4 deliberately did not edit `CLAUDE.md`**, which its card listed
  conditionally ("only if the procedure's wording needs to name the gate"). The
  file had 42 bytes of headroom at the time; the workstream measured it, declined,
  and put the reasoning in its test's docstring. The orchestrator later edited the
  file anyway for a different reason and had to consolidate to fit.
- **The `## Findings` "None." edge case does not exist in the shape the card
  described.** No in-table `| None |` row exists anywhere in `docs/`; the real
  shape is prose under the heading with no table. Both are handled.
- **`proposal` is excluded from the findings scan** — a vocabulary fact, not a
  judgement: a proposal carries `items`, not a `## Findings` table, and is
  admitted under keys like `PROP-1e160661206e` that contain no row number. Counted
  in the census as `not_case_opening`, never silent.
- **An `Area` column is not read as `type`.** Swept every committed findings table
  under five candidate producers: `Type`-column tables reproduce 48 real case IDs,
  `Area`-column tables reproduce zero. Such a table is reported
  `columns_unreadable` rather than guessed at.
- **No `Ownership collision:` was reported by any of the six workstreams.** Every
  cross-file need went through the report and was applied at its merge, before the
  raising attempt's `attempt_progressed`, so no deferral attempt was needed.
- **Guide digests were carried, not recomputed.** Every `hypothesis_digest` the
  three guides published reproduces exactly from the contract's stated formula;
  **no `root_cause_digest` or `approach_digest` does**. Per `start-impl`'s
  superseded-convention rule the published values were carried verbatim, keeping
  each guide's attempts comparable. Finding 2.

## Failed / skipped cards

None. All eight cards implemented.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Contract defect | ⚠️ medium | `lineage/schema.py` `reject_dynamic` | The dynamic-ref matcher rejects any string containing `/head`, which matches a *filename* as readily as a symbolic revision. Measured this run: registering an integration receipt at `docs/impl-guides/head-move-artifact_headmove_20260729.md` returned `DYNAMIC_REF:document_ref` and appended nothing; renaming the file to `tree-move-…` with no other change registered cleanly. The token is meant to catch `refs/head`-style revisions, and the guard has no anchoring to the revision portion of a locator, so any document whose path segment begins with `head` is unregisterable. | Match the tokens against the locator's revision component rather than the whole string, or anchor `/head` to a path boundary (`(?:^\|/)head(?:$\|/)`). Add a test registering an artifact whose basename legitimately starts with `head`. |
| 2 | Contract defect | ⚠️ medium | `references/lineage-v4.md` `## Case-scoped attempts, integration proof, and partial verification`; `art_v5p_findings_plan_20260729`, `art_pcp_findings_plan_20260729`, `art_fg_plan_20260729` | The contract fixes `root_cause_digest = sha256({"root_cause": <statement>})` and gives a reproducible worked example. All six `hypothesis_digest` values the three guides published reproduce exactly from the sibling formula; **not one of the six `root_cause_digest` / `approach_digest` values does**. Swept 9 key names × 6 text transforms × 4 wrapper forms, including the double-`canonical_json` trap the section itself warns about — no match. The anti-loop guard `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares exactly these digests, so values from two conventions silently stop discriminating retries, which is the failure the digest-input section exists to prevent. | Add a `root_cause_digest` worked example to the section beside the `hypothesis_digest` one, pinned by a test the way the planner contract pins others, so the value is reproducible from the document. Then re-derive whether the published values came from a third convention or from an ad-hoc value, and record which. |
| 3 | Process defect | ⚠️ medium | `impl-guide/SKILL.md`; the three 2026-07-29 guides' `#### Context` sections | Three of this run's eight cards were planned against premises that were false at the base commit: a report's ref sets described as git-diffable when `create_snapshot` always writes a content digest; the `recorded_at` recovery route described as passing a host-clock check when restating a future parent is ahead of it by definition; and a join placed on `graph.observations`, which holds no `producer_key` at all (216 observations, five keys each). Nothing in the planning skill requires a card's stated premise about code to be re-verified against that code before the card is written; the only thing that catches it is the implementing agent's "card conflicts with the code → trust the code". Two rounds have now hit this, five cards total. | Give `/impl-guide` a step that re-opens every file a card's Context section makes a claim about and states the claim was checked, the way `/start-impl` has "find all occurrences". A card whose premise cannot be verified should say so rather than assert it. |
| 4 | Process defect | ⚠️ medium | `start-impl/SKILL.md` `### Update CLAUDE.md (mandatory)`; `references/claude-md-template.md` | The mandatory post-implementation `CLAUDE.md` update has no guidance for a `CLAUDE.md` that is already at its 40,000-byte hard cap. It bound twice in this single run: once at 40,053 bytes when a workstream's required cross-file edit was applied, and once at 40,260 when the mandatory update itself was written. Both times the orchestrator had to invent the consolidation. A workstream had separately declined a conditional edit to the same file with 42 bytes of headroom. The step reads as append-only while the cap makes it a replace-or-overflow operation. | State in the mandatory-update step that the cap is checked first and that overflow goes to the project's named overflow target, with the same "move the detail, keep the rule" shape used twice here. Consider having the budget test print the current headroom so the number is available before the edit rather than after. |
| 5 | Process defect | ⚠️ medium | `impl-guide/SKILL.md` `## Handoff`; `lineage/model.py` `CASE_OPENING_ARTIFACT_TYPES` | A guide's `## Handoff — observations this planning run made about the pipeline` table reaches no case and now no detector either. `guide` is excluded from `CASE_OPENING_ARTIFACT_TYPES` by name, and the new unadmitted-findings scan derives its type set from that constant, so a guide's handoff rows are invisible to both. The three 2026-07-29 guides carry four such rows routed to "a scoped review" nobody has run; they have been unactionable since the guides were finalized and immutable. | Either route a planning run's own observations into an artifact type that can open cases, or say explicitly in the skill that a handoff row is a note to a human with no graph path and must be re-observed by a review to exist. The current wording implies a route that does not exist. |
| 6 | Process defect | ⚠️ medium | `start-impl/SKILL.md`; `references/skill-byte-budget.md` | `start-impl/SKILL.md` is 93,219 bytes against the general 88,000-byte cap, under a named exemption whose own text says the next round adding a procedure step "should expect to argue the split rather than absorb it. It crossed that line during the 2026-07-28 process-debt round." Two further rounds have added procedure steps since, both declining the split on the grounds that the reference says it must be argued in its own measured round — so the exemption's escalation clause has now been deferred three times by the same reasoning. | Run the measured split round the reference calls for, or delete the escalation clause and state the exemption as unconditional. The present state is a rule that fires and is then set aside every time, which is indistinguishable from no rule. |
| 7 | Process defect | 💡 low | `.review-lineage/v4/events/`; `docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md` and six other registered artifacts | The capability this run delivered immediately found 56 finding rows across 7 registered artifacts with no case on the graph, including the 14 rows of `art_pd_impl_report_20260728` that `CLAUDE.md` already describes as "remaining to be planned from that artifact". They are now detectable and admissible with one `ingest-findings --artifact-file` per artifact, but nothing schedules that, and the carry-forward rule refuses an artifact at a ref the head chain no longer carries forward — so the window is not open indefinitely. | Admit them artifact by artifact while their refs still carry forward, then plan what survives. Record which artifacts were refused and why, since a refusal is permanent and its reason is the only evidence left. |
| 8 | Efficiency | 💡 low | `lineage/model.py` `load_graph` | Every graph command re-materializes the whole projection from every event file. Measured at 412 events on a warm cache: `load_graph` alone 10.8 s, `lint` 9.9–15.4 s, one `resolve` 36.9 s under concurrent test load (2.5 s user, 11% CPU — I/O bound on ~400 small files). This run made roughly 30 such invocations across its four rounds, so ledger reading rather than agent work dominated its orchestration wall-clock, and the cost grows linearly with a ledger that only ever appends. | Measure before optimizing — the profile above says file I/O, not projection CPU. A read-only cache keyed by the event-set digest would preserve the "materialize from all events every time" guarantee while making repeat reads within one run cheap. |

## Suggested Memory Updates

**feedback — mutation-probe discipline is now three-layered.** Across 51 hand
probes this round, two failed in ways the existing rule already names: one came
back vacuous (a census bucket never populated by the sum test) and one reported a
setup error because its replacement string matched nothing. Both were diagnosed
by re-reading the DoD rather than by rewriting the test, and both were reported
rather than dropped. Worth remembering that the operator's standard here is to
report a probe that did not fire, not to quietly fix it — a probe that does not
fire is the failure mode this repository names by name.

## Follow-up
- Run `/impl-verify` to check DoD compliance
- Run `/redo-code-review` if this was a major implementation round
