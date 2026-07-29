# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_v5_process_plan_20260728` at `sha256:65391bccc04938635fc0ad94cda8cf6e28ee60b8d49c0dcb2e5462e54fcf9d7a`, producing run `run_v5_process_plan_20260728` / `attempt_v5p_a_snapshot_provenance`, `attempt_v5p_b_gate_commands`, `attempt_v5p_c_orchestration_rules`, `attempt_v5p_d_fig_export`, `attempt_v5p_e_carry_incidental`, `attempt_v5p_f_projection_text` / all 12 guide cases; guide scope 12; outstanding before this run 12, after it 0
- **Verification run / artifact:** `run_pd_v5p_verify_20260728` / `art_pd_v5p_verify_20260728`
- **Verified ref set:** `repo_claude_skills` / `toolkit` → head, tree and content digest all `sha256:b68e01fb82d5d5c0424551bda5ad9a3d9b06e99d6e90a9b3d7faa917884a954e`
- **Graph frontier:** `evt_pd_impl_artifact` before the verify events
- **Authority:** only this report's passed `verification_recorded` event may set
  listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** Verifies the twelve v5-process-debt cards at `sha256:b68e01fb…` — all twelve satisfied, one (IMPL-2) by a recorded-convention file rather than the card's repository-event route because that route and the card's own ownership map were jointly unsatisfiable — with the four gates green, six guards independently mutation-probed, the `.fig` failure path demonstrated by a scripted dry run against the changed block, and the published-gate-command claim re-demonstrated live by running all four commands and re-verifying the tree digest unchanged.
- **Delivery state:** verified. `verified` means this report's checks passed; it does not mean merged, pushed, or deployed.
- **Provenance:** guide `docs/impl-guides/v5-process-debt-artifact_v5_process_plan_20260728.md`@`sha256:b68e01fb…`; implementation report `docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md`@`sha256:22226b72e5ac1c28640a9491746445f0d906de160e884ff7e496db402a459c2b` (`art_pd_impl_report_20260728`); verification — `python3 -m unittest discover -s tests -t .` 590 OK, `python3 -m ruff check . --cache-dir /tmp/claude-skills-ruff-cache` clean, `python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache` clean over 13 files, `COVERAGE_FILE=/tmp/claude-skills-coverage python3 -m coverage report` 77.5% branch against `fail_under=73`, `./install.sh` 17 skills / 34 links, `lint --root .` complete with `document_integrity` 66/66 verified, `verify-snapshot` complete at the verified ref before and after every probe.
- **Live/deployment boundary:** not checked for deployment; nothing was pushed, merged upstream or deployed by this run. No live URL exists.
- **Retrieval terms:** snapshot manifest persistence verified; recorded exclusion set as project convention; gate commands re-demonstrated head-neutral; orchestrator-owned DoD marker round trip; temp-then-rename `.fig` failure path; carry-and-guard cards judged on the guard

## Verification moment
- **Date:** 2026-07-28 22:40:48
- **Branch:** main
- **Commit:** 6cc72e836d6b554c0c03ac1f395955f074d7ce39 — docs: record the process-debt round's implementation report and round-3 receipt
- **Impl guide:** docs/impl-guides/v5-process-debt-artifact_v5_process_plan_20260728.md
- **Source reports:** docs/impl-guides/v5-remediation-impl-artifact_v5_impl_report_20260728.md (the guide's source); docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md (the attempt's implementation report)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.24.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 12 |
| ✅ Implemented | 11 (91.7%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 1 (accepted) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 51 |
| DoD points met | 51 (100%) — one met by a different mechanism, annotated at IMPL-2 |
| Tests required | 12 cards name test scenarios; 9 require new tests |
| Tests existing | 9/9 (100%) |
| Tests passing | 590 / 590 |
| Branch coverage (changed files) | 77.5% total; `cli.py` 92.0%, `linter.py` 95.7%, `snapshot.py` 83.7%, `projection.py` 87.3%, `legacy_bootstrap.py` 73.1% |
| Mutation score (changed files) | N/A — quality tier 2, no mutation tooling. 6 hand-run probes this verification, all restored |
| New findings (holistic audit) | 4 |

## Completion score: 100%

(11 implemented + 1 implemented-differently-and-accepted) / (12 − 0) × 100. A 🔀
whose goal is achieved is counted as implemented; no card scored 0.5.

---

## Per-card verification

### IMPL-1: Persist the snapshot manifest beside its run — ✅

**Status:** The contract gained a named subsection stating the rule, its path, its reason, its bound flows and its two limits; eleven scoped tests pin it.

**DoD checklist:**
- [x] Contract states the rule, names the path, says why — `references/lineage-v4.md` `#### The manifest is persisted, not scratch`, `**Write it to `.review-lineage/pending/<run_id>.snapshot.json` and leave it there.**`, with "A head whose manifest was never written therefore cannot be re-derived by anyone, including the run that recorded it"
- [x] Bound flows named rather than left to interpretation — "**Which flows this binds, derived rather than listed:** every command that takes a manifest already reads one off disk", enumerating `ingest-review`, `ingest-proposal`, `legacy-bootstrap-preflight`, `bootstrap-legacy-ledger`, `legacy-detached-verify-preflight`. Derived, not listed — the shape the project's own enumeration-drift lesson asks for
- [x] Exact-string test pinned, scoped between anchors, mutation-checked — `tests/test_lineage_v4_validation.py`, `SnapshotManifestPersistenceContractTests`, scoped by `section(self.raw, "### Bootstrap…", "### Incompatible…")` and separately by `### Artifact finalization order`; its own docstring states why the scoping is needed (both sections are cited by name elsewhere)
- [x] Suite passes, `ruff` and `mypy` clean — 590 OK, both clean

**Tests:** Unit ✅ (contract sentence present and scoped, incl. a raw-newline heading-uniqueness assertion); Integration ✅ (`test_cli_snapshot_leaves_a_verifiable_manifest_at_the_stated_path` drives `cli_main` against a throwaway root). Edge cases all pinned: writing into `.review-lineage/pending/` cannot move the head (asserted against the real walker, not against the exclusion list), a manifest for an unrecorded head is clutter, the rule is forward-looking only.

**Architecture:** ✅ contract change in `references/lineage-v4.md`, test in the workstream's own file.

**Notes:** This verification is itself an instance — its manifest is at `.review-lineage/pending/run_pd_v5p_verify_20260728.snapshot.json` and re-verified `complete` at the end of the run.

---

### IMPL-2: Record the exclusion set as a project convention — 🔀 (accepted)

**Status:** Implemented through `.review-lineage/snapshot-exclusions.json` unioned in by `create_snapshot`, not through the repository event the card recommended.

**DoD checklist:**
- [x] *(met by a different mechanism)* The exclusion set a run uses is derivable **from a recorded project convention** rather than chosen by the skill — `lineage/snapshot.py` `RECORDED_EXCLUSIONS_PATH`, `recorded_exclusions()`, `canonical_exclusions()`. The card's route — a payload key on the repository event — needed `schema.py`, `projection_handlers.py`, `model.py` and `cli.py`, four files against an ownership map assigning three, and `_apply_repository` stores only `repo_key`/`initial_ref_set`, so the key would sit on disk unreadable through any sanctioned path. The card's `New files: none` and its own ownership map were jointly unsatisfiable; one 17-line JSON file was the cheaper constraint to give up. Card conflicts with the code → trust the code.
- [x] Union-with-defaults invariant preserved — three additive layers, none able to narrow another; `_normalise_exclusions` still has no include side
- [x] The no-recorded-set case stated explicitly — "A repository that has recorded nothing gets `DEFAULT_EXCLUSIONS` and nothing else. That is the entire fallback"
- [x] Historical ref sets remain reproducible, with the reason in one line — `verify_snapshot` passes `apply_recorded_exclusions=False` and the contract states why editing `DEFAULT_EXCLUSIONS` would be the wrong route. Re-checked live: `verify-snapshot` re-derives `sha256:b68e01fb…` from its own recorded inputs
- [x] Suite passes, `ruff`/`mypy` clean

**Tests:** Unit ✅ (recorded set derived; absent file yields the defaults; a recorded set omitting a default still yields every default; an entry without a `reason` is refused). Integration ✅ (two snapshots of one tree under one recorded set produce one digest — exercised for real by this verification, twice, either side of six mutation probes).

**Architecture:** ⚠️ see finding 2 — the change also touched `lineage/legacy_bootstrap.py` (`DEFAULT_EXCLUSIONS` → `canonical_exclusions`), a file no workstream in this guide owns. The edit is **correct and necessary** — without it the legacy path would reject every manifest carrying a recorded set — and it is exactly the collision case IMPL-6 of this same guide was written to sanction. What is missing is only its record in the implementation report's Files-changed column.

**Notes:** The deviation is recorded in the implementation report's `## Deviations from plan`, which is where it belongs.

---

### IMPL-3: Keep machine-local agent state out of the audited tree — ✅

**DoD checklist:**
- [x] A permission grant during a run no longer changes the recorded head — `.claude/settings.local.json` is the first recorded entry; the snapshot manifest this run wrote lists it among its effective exclusions
- [x] `DEFAULT_EXCLUSIONS` unchanged — confirmed; the recorded route is additive
- [x] The reason is written where a reader meets the exclusion — the entry carries a 3-sentence `reason` field, and the reader refuses an entry without one

**Tests:** Unit ✅ (a tree differing only in that file yields one digest). Integration ✅ (`.claude/settings.json` still participates — `test_recorded_exclusions_…` asserts the non-local file stays in scope). Edge cases: `.claude/worktrees` not duplicated ✅; `.claude/settings.json` not excluded ✅.

**Architecture:** ✅. Measured effect: the audited tree went from 242 to 157 entries — 158 in this run's manifest.

---

### IMPL-4: Publish the gate commands with their cache redirection — ✅

**DoD checklist:**
- [x] Every gate command published in either file carries its cache redirection — `CLAUDE.md` Environment & Setup publishes all four with `--cache-dir` / `COVERAGE_FILE` applied; `references/quality-feedback-loop.md` states the placement rule portably and refuses to hard-code this repository's flags, which the card's own edge case requires
- [x] **(orchestrator-confirms)** Running the published commands verbatim leaves the tree digest unchanged — **re-demonstrated by this verification, not accepted on the orchestrator's record.** All four published commands were run at `sha256:b68e01fb…`; `verify-snapshot` afterwards returned `complete` at the identical digest, and `.ruff_cache/`, `.mypy_cache/` and `.coverage` were all absent from the tree. The orchestrator's own record (94b249cf → 94b249cf identical; bare forms → 532e7b68; back to 94b249cf after deleting the caches) is consistent with it
- [x] The reason stated in one clause beside the commands — "each tool's generated cache redirected outside the tree so a local run cannot move the snapshot head it is about to record"
- [x] `CLAUDE.md` within its cap — 39,867 of 40,000
- [x] Suite passes

**Tests:** Integration ✅ (performed live, above). Unit ✅ (`wc -c` under cap).

**Architecture:** ✅ Also propagated to `.github/workflows/tests.yml`, and the Gotchas entry the card's edge case names was updated rather than left to disagree ("**Fixed at the source, not by cleanup**").

**Notes:** The report records a second bare-command site the card never named, found and fixed.

---

### IMPL-5: Mark DoD items only the orchestrator can run — ✅

**DoD checklist:**
- [x] The card format carries the marker with its criterion — `impl-guide/SKILL.md`: `**(orchestrator-only)**` and `**(orchestrator-confirms)**` on the DoD line, plus "**Mark a DoD item orchestrator-owned when satisfying it reads state the executing…**"
- [x] `start-impl` collects them at a named step — `start-impl/SKILL.md` `### Worktree merge protocol`, with the step ordered before the round commit
- [x] The two texts agree — pinned in both directions by `test_the_marker_impl_guide_writes_is_the_marker_start_impl_reads`
- [x] Exact-string test pins both halves, scoped, mutation-checked — `OrchestratorOwnedDoDContractTests`, which additionally asserts the cross-references are **outside** the scoped regions, so a pointer cannot satisfy a pin. That is the shape the project's own gotcha demands
- [x] Suite passes

**Tests:** Unit ✅ ×9 including the criterion-is-missing-state pin, the partly-owned expression, and the graphless-root `not applicable` escape.

**Architecture:** ✅ marker written by one skill, read by another, and now also read by this one — `impl-verify/SKILL.md:248` consumes it, which is how the four orchestrator-owned items in this round were scored.

---

### IMPL-6: Ownership rule for a breaking API removal — ✅

**DoD checklist:**
- [x] The rule covers the case where reporting without editing is impossible — `start-impl/SKILL.md:440-473`
- [x] The workstream report has a named place — `Ownership collision: {file I do not own + the minimal edit I applied + what it broke, or none}`
- [x] The merge protocol states what it does with it — "Re-check the region once every… then re-run the suite"; `### Worktree merge protocol` step re-checks every `Ownership collision:`
- [x] Exact-string test pins the rule, scoped, mutation-checked — `BreakingChangeOwnershipContractTests`, including `test_the_permission_is_bound_to_build_or_import_and_nothing_wider` and `test_an_unbounded_collision_is_routed_to_the_scope_rule`, which close the card's "must not become general permission" edge case
- [x] Suite passes

**Architecture:** ✅ and it was used for real in the same round, by IMPL-2 above — which is also where finding 2 shows the reporting half not completing its journey into the registered artifact.

---

### IMPL-7: Record the stale-base rate as a characteristic — ✅ (carried and guarded)

**Status:** No production change required; the card sanctions that outcome explicitly, and the attempt's weight is the guard. Judged on the guard, not on the diff.

**DoD checklist:**
- [x] Current text verified against the card and the finding, verdict recorded — the rate reads as a characteristic at `start-impl/SKILL.md:554-560` (**3 of 3**, **5 of 6**, **9 of 9**), `Started from base` is mandatory (`:595`, `:912`), and the harness-side fix is stated as out of this repository's control. Verdict recorded in the commit body and in the implementation report row 7
- [x] A test pins the rates and the mandatory field, scoped between anchors — `AgentBaseVerificationContractTests`, `RATE = re.compile(r"\*\*(\d+) of (\d+)\*\* agents stale")` over the scoped briefing, plus the `Started from base` pins
- [x] Mutation-checked — **independently re-probed by this verification**: `**9 of 9**` → `**10 of 9**` fails `test_every_stated_rate_is_a_rate` with "more agents were stale than were launched" and `test_the_rate_is_stated_as_a_characteristic_across_three_runs`; file restored byte-for-byte
- [x] Suite passes

**Tests:** Unit ✅ ×3, all shape-based: the rates are found by regex, each is checked to be a rate (stale ≤ launched), the count stated in prose must equal the number of rates listed, and the recovered total must be their sum. The card's edge case — "a fourth measurement will be added later; pin presence and shape, not a hard-coded count of three" — is satisfied by construction.

**Notes:** This is a completed card, not a skipped one. The case had never carried an attempt, and an attempt is what the contract requires.

---

### IMPL-8: Capture full baseline output — ✅

**DoD checklist:**
- [x] The baseline step requires full output capture, not a summary line — `start-impl/SKILL.md:219` "**Capture every baseline run whole, into a file outside the audited tree.**" with the measured motivation beside it
- [x] The destination is named and outside the audited tree — `BASELINE_LOG="${TMPDIR:-/tmp}/impl-baseline-$(date +%Y%m%dT%H%M%S)-tests.log"`, with the reason tied to the snapshot rule
- [x] The rule says what to do on an intermittent failure — one re-run: fails again → **stop**, blocked round; green → **record and continue**. One option picked, as the card required
- [x] Suite passes

**Tests:** Unit ✅ `BaselineOutputCaptureContractTests`. Edge cases: the bound is stated as **retention, not bytes**, with the argument for why truncation is the defect being fixed; a reproducing failure is explicitly a blocked round.

**Architecture:** ✅ Applied at the sibling site too (`### Final check`), which the card did not name — the "find all occurrences" habit working as intended.

---

### IMPL-9: Temp-then-rename the `.fig` export — ✅

**DoD checklist:**
- [x] A failed or interrupted export leaves any pre-existing `.fig` byte-identical — **demonstrated by a scripted dry run**, not assumed: the changed block lifted verbatim with `zip` stubbed to a non-zero exit reports `outFig byte-identical: true`. The pre-fix shape run as a contrast (`rmSync` then a failing `zip`) reports `outFig still exists: false`
- [x] A successful export produces the same `.fig` — the only line that touches `outFig` is `fs.renameSync(tmpFig, outFig)`; the archive content and `zip` arguments are unchanged
- [x] The temp file is removed on every failure path — `cleanupTmpFig()` in the `catch`, covering both a non-zero `zip` exit and a failed rename; probe reports `temp file removed: true`, `no stray tmp beside: true`
- [x] The behaviour is demonstrated and the method stated — the implementation report says "regression contrast against pre-fix code"; this verification re-ran it as a scripted dry run and reports the output above

**Tests:** Unit ✅ / Integration ✅ by dry run (no unit test file — the tool's dependencies install in the target prototype, which is what the card anticipated). `node --check` clean on Node v25.8.2.

**Edge cases:** temp beside the target, not `os.tmpdir()` — stated in the code comment with the cross-filesystem reason ✅; pid + random suffix ✅; non-zero `zip` exit treated as a failure path ✅.

---

### IMPL-10: Carry the ingress `recorded_at` escape — ✅ (carried and guarded)

**DoD checklist:**
- [x] Each of the four ingresses shown to accept a caller-supplied `recorded_at`, by execution — three new behavioural round trips added for `ingest_review`, `ingest_proposal` and `ingest_merged_review`; `ingest_findings` was already driven
- [x] The guard fails when the escape is removed — **independently re-probed**: disabling the `event["recorded_at"] = recorded_at` assignment in the `ingest_review` body turns `test_a_future_stamped_head_refuses_an_ingress_and_the_restatement_is_accepted` red with `'complete' != 'invalid'`; restored byte-for-byte. This is the probe that matters — the pre-existing signature and CLI-passthrough tests do **not** catch a dropped escape in the function body, which is precisely the thin spot the card asked to find
- [x] The relationship to `case_a6b0bce734baae55e9159d6b` is stated — in the commit body: same defect, two producers, closed here by carry-and-guard rather than repair
- [x] Suite passes, `ruff`/`mypy` clean

**Notes:** Two producers observed one defect and the graph correctly records both cases. The neighbouring case is `verified_resolved`; this one closes on its own attempt, which is what the contract requires and what did not exist before.

---

### IMPL-11: Carry the defect-encoding fixture — ✅ (carried and guarded)

**DoD checklist:**
- [x] The fixture verified to derive its locator from admitted graph state — `tests/test_lineage_v4_cli_flags.py:157` builds `document_ref` from `h.graph.repositories[h.primary_repo_id]['repo_key']` and `moved[0]['head']`, with the binding rule quoted in a comment directly above it. Re-read at the verified ref, not taken from the handover note
- [x] The scan across `tests/` performed and reported, including the negative — reported in the commit body: every other `document_ref` construction is the real-snapshot pattern, a deliberate-refusal fixture, or the deliberately-bare projection path
- [x] Any further instance fixed or exempted — none found
- [x] Suite passes

**Tests:** ✅ the suite passes with the write-time binding active, and the deliberate-refusal fixtures still assert their refusals (`DOCUMENT_REF_REVISION_NOT_ADMITTED` still has a test asserting it).

**Notes:** No new test was added and none was required — the card's DoD asks for verification, a scan and a disposition. The standing guard here is the production write-time binding itself: a fixture regressing to the project key at an unadmitted revision now fails at registration, which is the exact failure mode the old fixture masked.

---

### IMPL-12: Give `project-cases` the subject text — ✅

**Status:** Route 2 taken — the contract restates the check against what the command already returns — with route 1's rejection recorded and measured, plus the one field that makes the restated check sound.

**DoD checklist:**
- [x] One route taken, the other's rejection recorded — `references/lineage-v4.md` `#### Matching a described subject to a case`: `title` is the only subject text the graph holds, no event type carries `problem` or `location`, so the comparison is of wording and is reported as such. Route 1's rejection is measured, not asserted: the `findings_observed` payload's `case.title` is byte-identical to the case title and present only for `match: new`. Established across all 335 events at planning time; re-confirmed here — the card's premise that `title` was not returned was **false at the base**, and `project-cases` has always returned it
- [x] `project-cases` stays read-only and appends nothing — used repeatedly by this verification against a live ledger; the frontier did not move
- [x] The output shape change does not break existing consumers — the Known Issues preamble, this skill's case-outcome table and `merge-reviews`' `last_ingress_match` all still parse; the addition is a `TITLE_TRUNCATED` marker in `absent`, costing 196,564 → 197,104 bytes (+0.27%)
- [x] Suite passes, `ruff`/`mypy` clean

**Tests:** Unit ✅ `SubjectToCaseMatchingTests`; **both halves independently re-probed**: blanking `"title": case["title"]` turns `test_a_subject_is_matchable_from_projection_output_alone` and `test_title_is_returned_for_every_case` red; disabling the truncation check turns `test_a_truncated_title_is_flagged_inconclusive_not_returned_as_a_miss` and `test_a_complete_title_is_never_flagged_however_long_it_is` red. Both restored byte-for-byte.

**Edge cases:** truncation detected by the ellipsis rather than a length threshold — correct, and load-bearing: on this ledger one *untruncated* title is exactly as long as the 20 truncated ones, so a threshold would have produced a false positive. Output cost stated. All 20 cases this round carry `TITLE_TRUNCATED`, which is the marker doing its job.

**Architecture:** ✅ `lineage/projection.py` and the contract, both inside workstream F's stated ownership.

**Notes on execution, not on code:** workstream F owned **no test file** — the guide's ownership map assigns four test files to round-1 workstreams and none to it. It wrote 12 tests, mutation-probed six pins, reverted them out of respect for exclusive ownership and handed them over as a patch, which the orchestrator applied at the round-3 merge (`17eb61a`, `tests/test_lineage_v4_projection.py` +154). The tests are in the tree and passing; they are simply not in the agent's own commit. That planning defect is already row 4 of the implementation report's findings table and is deliberately not restated here.

---

## Holistic audit

### Consistency across cards — ✅

The two cross-guide collisions the guide predicted both landed cleanly. `CLAUDE.md`'s Environment & Setup paragraph carries **both** IMPL-4's cache redirection and pc-process IMPL-5's `mypy` scope caveat in one sentence, and `.github/workflows/tests.yml` carries the same two reasons as adjacent comments. `references/quality-feedback-loop.md` carries both as portable rules without hard-coding this repository's flags or its `files = ["lineage"]`. `lineage/cli.py`'s request-key whitelist is one parameterized mechanism shared by four handlers rather than four copies — asserted by test that the helpers carry no handler name, no whitelist name and no reason prefix. No duplication was introduced.

### Regressions — ✅

590 tests pass (baseline 445, +145). `ruff` clean, `mypy` clean over 13 files. `./install.sh` re-links 17 skills / 34 links with no broken symlink. `lint --root .` is `complete` with zero errors and zero warnings, 66 of 66 registered documents byte-verified. No test was edited to accommodate a rename.

### Missed aspects — ✅

The guide's source report (`artifact_v5_impl_report_20260728`) had 12 findings and all 12 became cards; none was dropped by severity filter. The one part of a finding the guide did not bind — the `.fig` exporter's missing **timeout wrapper**, where the source finding said "no temp-and-rename *and* no timeout wrapper" — is correctly flagged by the implementer rather than silently done or skipped, and is already row 10 of the implementation report's findings table. It is not restated here: a reworded row would open a second case beside it. The same applies to the six other process defects that report carries.

### Implementation cleanliness — ⚠️

Every event this round appended is stamped in local CEST wall-clock labelled `Z`
— the head `evt_pd_impl_artifact` reads `2026-07-28T22:55:10Z` while true UTC at
the moment of this verification was `2026-07-28T20:59:20Z`, a skew of exactly the
`+02:00` offset. That is finding 4, and it changed how this report's own events
had to be written: the contract's sanctioned route is to restate the parent's
`recorded_at` rather than to wait, so every event of this verification carries
`2026-07-28T22:55:10Z`, which equality accepts and which never widens the skew.

Otherwise clean: no debug code, no commented-out blocks, no `TODO`/`FIXME`/`XXX` in any changed source file. Documentation was updated in the same round: `CLAUDE.md` (Known Issues re-derived from the graph over 97 cases, coverage figure, two Gotchas entries, a new Writing-Skills rule), `docs/pipeline-notes.md` (four overflowed entries), `CHANGELOG.md` (a `[1.24.0]` entry). No migrations. One release-step omission — see finding 1.

### Quality metrics — ✅

Scope taken from `art_pd_impl_report_20260728` > Results > Files changed, cross-checked against `git diff b0d1309..HEAD --name-only`; the cross-check is what produced finding 2. Branch coverage 77.5% total against `fail_under=73`, up from 76.7% at baseline. Per changed module: `cli.py` 92.0%, `linter.py` 95.7%, `projection.py` 87.3%, `snapshot.py` 83.7%, `ingress.py` 79.8%, `legacy_bootstrap.py` 73.1%. No new module landed under-covered; the lowest, `legacy_bootstrap.py`, was touched by two lines and is unchanged in character. Mutation tooling does not exist here (tier 2) and its absence is not a gap; six hand-run probes were performed by this verification instead, each restored and the tree digest re-verified afterwards.

### Security & performance of new code — ✅

No new inputs, endpoints or authorization surfaces. The one added cost is `lint`'s per-artifact read (pc-process IMPL-2, verified in that guide's report): one read per registered artifact, no network, no opt-out. `project-cases`' added marker is O(1) per case over text already loaded. The `.fig` change removes a destructive `rmSync` and adds a rename — strictly safer. No unbounded loops or retries introduced.

---

## Findings (sorted by severity)

These four are new to this verification and are deliberately disjoint from the
14 rows of `art_pd_impl_report_20260728`, which remain to be planned from that
artifact; restating one of them here would open a second case beside it. All four
are round-wide, so they are recorded **once**, here, and the other three
verification reports of this round point at them rather than rewording them.

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | Release-step gap | ⚠️ medium | holistic | `version.txt`; `CHANGELOG.md`; git tags | The round released 1.24.0 — `version.txt` says `1.24.0` and `CHANGELOG.md` carries a `## [1.24.0] - 2026-07-28` entry — but no annotated tag was created, so `git tag --list 'v*' --sort=-version:refname \| head -1` returns `v1.23.0`. `CLAUDE.md`'s own release step states these two must be equal and that an untagged release makes `session-wrap-up`'s manifest comparison silently degrade to "first release candidate". Step 4 of a documented 4-step procedure was skipped, and nothing in the round's gates checks it. | Create the annotated tag on the commit whose `version.txt` holds `1.24.0` (`git tag -a v1.24.0 -m "1.24.0"` on `17eb61a`), and add the equality to a gate so a future round cannot ship a version whose tag is missing. |
| 2 | Provenance gap | ⚠️ medium | holistic | `docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md` `## Results` Files-changed column | The Files-changed column omits source files the round actually changed: `lineage/legacy_bootstrap.py` (changed by v5-process IMPL-2 in `9fb4618`, outside workstream A's ownership map and exactly the collision case IMPL-6 sanctions) and `merge-reviews/SKILL.md` (changed at the round-3 merge in `17eb61a`, documenting the refusal pc-verify IMPL-1 added). `impl-verify/SKILL.md` §3e scopes coverage and mutation from that column, so a verifier following the documented route would have scoped away the round's lowest-covered touched module. The collision rule requires the workstream report to carry `Ownership collision:`; nothing requires it to reach the implementation report, which is the artifact the graph holds. | Make `/start-impl`'s report step derive the Files-changed column from `git diff {base}..{result} --name-only` rather than from each card's stated scope, and require every `Ownership collision:` line to appear in the implementation report's Deviations section. |
| 3 | Clock defect | ⚠️ medium | holistic | `.review-lineage/v4/events/`, the 2026-07-28 process-debt round's hand-authored `--event` documents | Every event this round appended carries local CEST wall-clock labelled `Z`. The head `evt_pd_impl_artifact` reads `2026-07-28T22:55:10Z`; true UTC when this verification ran was `2026-07-28T20:59:20Z` — a skew of exactly `+02:00`, the local offset. `utc_now()` has always produced a correct instant, so every skewed stamp came from a hand-authored event document. The consequence is stated in the contract and was live during this run: any writer using `utc_now()` is refused with `RECORDED_AT_PRECEDES_PARENT` until real time catches up, which for this head is about two hours. This is the recurrence the contract already describes ("~1h50m ahead of true UTC and refused every ingress for that long"), and it is distinct from `case_9bc8342adf64a2385d92377a`, whose escape hatch works — it was mutation-probed in this verification. | Stop hand-writing `recorded_at`. Where an event document must be authored by hand, omit the field and let the writer stamp it, or emit the real offset (`2026-07-28T22:55:10+02:00`) rather than relabelling local time as `Z`. A writer-side check that refuses a `Z` stamp more than a few seconds ahead of the host's own UTC clock would have caught every one of them at the moment of writing. |
| 4 | Evidence gap | 💡 low | IMPL-2 (v5-verify guide), IMPL-5 (pc-process guide) | `docs/impl-guides/process-debt-impl-art_pd_impl_report_20260728.md`; the two cards' DoDs | Two DoD bullets require a *result to be reported* — v5-verify IMPL-2's "the file is scanned for other inlined figures of the same kind and the result reported, including the negative", and pc-process IMPL-5's "both forms are demonstrated in the implementation report — clean without a path, noisy with one". Neither result reached any registered artifact; the commit bodies assert the conclusions without the scan or the output. Both facts held when this verification re-established them (every other figure in `skill-byte-budget.md` is still exact; `mypy` is clean over 13 files and `mypy lineage tests` reports 97 errors), so nothing is wrong — but a report-the-result bullet has no guard and closes by omission, which is the same shape as the inventory bullet that produced `case_afa70a753ea3422cdc8a4763`. | Have `/impl-guide` mark a bullet whose deliverable is a *record* the same way it now marks an orchestrator-owned one, and have `/start-impl`'s report step refuse to close a marked bullet without pasted output. |

## Recommendation

✅ **Implementation complete** — all 12 cards implemented, 51 of 51 DoD points
met, no critical findings, every gate green at the verified ref. This guide's
iteration can be closed. The three findings above are process work for a later
round, not blockers, and none of them contradicts a card.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_dd27ddd2237154c4ffb3957f` | 1 (`attempt_v5p_a_snapshot_provenance`, `hyp_8285e3c4a3184d06`) | not_observed | verified | verified_resolved | IMPL-1; `references/lineage-v4.md` `#### The manifest is persisted, not scratch`; `SnapshotManifestPersistenceContractTests`; this run's own manifest at `.review-lineage/pending/run_pd_v5p_verify_20260728.snapshot.json` re-verified `complete` |
| `case_c468e83cbcdf5e4271c73a7d` | 1 (`attempt_v5p_a_snapshot_provenance`, `hyp_8285e3c4a3184d06`) | not_observed | verified | verified_resolved | IMPL-2; `.review-lineage/snapshot-exclusions.json` + `lineage/snapshot.py` `canonical_exclusions`; `verify-snapshot` re-derives `sha256:b68e01fb…` from its own recorded inputs |
| `case_3efc617e93080ef61837317f` | 1 (`attempt_v5p_a_snapshot_provenance`, `hyp_8285e3c4a3184d06`) | not_observed | verified | verified_resolved | IMPL-3; `.claude/settings.local.json` recorded with its reason; the manifest this run wrote lists it among 8 effective exclusions, tree 158 entries |
| `case_2800e438b1e2ebe4e3a46cd6` | 1 (`attempt_v5p_b_gate_commands`, `hyp_17e1a80ce28ded95`) | not_observed | verified | verified_resolved | IMPL-4; all four published commands run verbatim at `sha256:b68e01fb…`, `verify-snapshot` afterwards `complete` at the identical digest, no in-tree caches |
| `case_878d272fd27199966986ebf6` | 1 (`attempt_v5p_c_orchestration_rules`, `hyp_f8a24e2ad6d09078`) | not_observed | verified | verified_resolved | IMPL-5; markers in `impl-guide/SKILL.md:506-532` and `start-impl/SKILL.md:647-648,773,960`; `OrchestratorOwnedDoDContractTests` incl. the cross-reference-outside-scope assertion |
| `case_a8a75c45f063d8980ad93b19` | 1 (`attempt_v5p_c_orchestration_rules`, `hyp_f8a24e2ad6d09078`) | not_observed | verified | verified_resolved | IMPL-6; `start-impl/SKILL.md:440-473,896,905-909`; `BreakingChangeOwnershipContractTests` |
| `case_6936be2c308236532164d862` | 1 (`attempt_v5p_c_orchestration_rules`, `hyp_f8a24e2ad6d09078`) | not_observed | verified | verified_resolved | IMPL-7 carry-and-guard; rates at `start-impl/SKILL.md:554-560`; guard mutation-probed here — `**9 of 9**` → `**10 of 9**` turns `test_every_stated_rate_is_a_rate` red, restored |
| `case_ef96cbdf569e0ba83acc4f46` | 1 (`attempt_v5p_c_orchestration_rules`, `hyp_f8a24e2ad6d09078`) | not_observed | verified | verified_resolved | IMPL-8; `start-impl/SKILL.md:219-250` and the `### Final check` sibling site; `BaselineOutputCaptureContractTests` |
| `case_d3e3a72af947628cfdd210f2` | 1 (`attempt_v5p_d_fig_export`, `hyp_56f93bccc5ac0ea5`) | not_observed | verified | verified_resolved | IMPL-9; `design-prototype/tools/generate-fig.js:405-427`; scripted dry run of the changed block with a failing `zip` → pre-existing `.fig` byte-identical, temp removed; pre-fix contrast → target already gone |
| `case_9bc8342adf64a2385d92377a` | 1 (`attempt_v5p_e_carry_incidental`, `hyp_f0f72af343194ef8`) | not_observed | verified | verified_resolved | IMPL-10 carry-and-guard; three new behavioural round trips in `IngressRecordedAtEscapeTests`; guard mutation-probed here — disabling the body assignment gives `'complete' != 'invalid'`, restored |
| `case_c6a0a430477788f097f59d8c` | 1 (`attempt_v5p_e_carry_incidental`, `hyp_f0f72af343194ef8`) | not_observed | verified | verified_resolved | IMPL-11 carry-and-guard; `tests/test_lineage_v4_cli_flags.py:148-167` re-read at the verified ref — locator derived from `graph.repositories[…]['repo_key']` and an admitted head; scan reported, negative |
| `case_5e5bea8df21e72c8da1663da` | 1 (`attempt_v5p_f_projection_text`, `hyp_3220a1c9aca2272a`) | not_observed | verified | verified_resolved | IMPL-12; `lineage/projection.py:181,204` + contract `#### Matching a described subject to a case`; both halves mutation-probed here, restored |

All twelve covered cases resolve, so the aggregate `verification_recorded`
outcome is `passed`. `outstanding_case_ids` before this run was all twelve guide
cases; after it, none. No case carries `history_incomplete`, so no
`legacy_reconciled` flag applies. No case stands at three or more attempts —
every one is at its first, which is the state the round was run to create.

## Suggested CLAUDE.md Updates

### Known Issues Updates
- **RESOLVED — remove:** the twelve cases above leave *Open cases on the graph*. After all four verification reports of this round, the "20 process cases, `attempt_count: 1`" block is empty and only the four capability cases (`case_064fdb1c5143b09e75a4552e`, `case_3907d37f34ef2ca7352cecfd`, `case_be1f9051273bfbc33cb232ce`, `case_d1906ee0a7f8e27c1a0eaadb`) remain open. Re-derive both sections from the graph rather than editing them, as the preamble requires.
- **ADD:** finding 1 above — 1.24.0 is released in `version.txt` and `CHANGELOG.md` but untagged, so `git tag --list 'v*' --sort=-version:refname | head -1` disagrees with `version.txt`.
- **ADD:** finding 3 above — the ledger head is stamped ~2h ahead of true UTC (local CEST relabelled `Z`), so a writer using `utc_now()` is refused until real time catches up; restate the parent's stamp rather than waiting.

### PI Additions
- **Gotchas:** a DoD bullet whose deliverable is a *record* rather than a change closes by omission and nothing detects it. Two bullets this round asked for a scan result and a demonstration; both conclusions were correct and neither reached a registered artifact. This is the reporting half of the recorded "a fix that names its sites will be incomplete" pattern.
- **Gotchas:** an implementation report's Files-changed column is derived from card scope, not from the diff, so a sanctioned ownership-collision edit disappears from it — and `impl-verify` §3e scopes its quality metrics from exactly that column. Cross-check with `git diff {base}..{verified} --name-only`.

### Pattern Clarifications
- **Writing Skills / Versioning:** the release step's four items are stated in order but only three of them are checked by anything. Say which gate owns the tag equality, or the fourth will be skipped again.

### New Patterns to Document
- **Orchestrator-owned DoD items** (`**(orchestrator-only)**` / `**(orchestrator-confirms)**`) are now a three-skill mechanism: written by `impl-guide`, run by `start-impl` at a named merge step, read by `impl-verify` when scoring a DoD. The third leg is new this round and is what let this verification score four such items against the orchestrator's record instead of against an agent's unchecked box.

## Suggested Memory Updates

**feedback — a card's premise is not evidence, and this round proved it pays.**
Four of this round's twenty cards were implemented against their own card's
rejection or correction, each time because the implementer re-opened the file
instead of trusting the card. Two of the four premises were simply false at the
base. The user's standing preference to read the named artifact before reasoning
about it is the rule that saved those four cards.

**Why:** verification could confirm all four independently — `legal-review`'s
description has carried the self-delta sentence since its creation commit, and
`project-cases` has always returned `title` — so the cost of trusting the card
would have been two "fixes" to text that was already correct.

**How to apply:** when a card, finding or report asserts the state of a named
file, open the file before acting. Where the file disagrees, the file wins and
the disagreement is a finding.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/v5-process-verify-art_pd_v5p_verify_20260728.md`
with this exact verification artifact (`art_pd_v5p_verify_20260728`), its case
IDs, and the graph frontier this run leaves.
