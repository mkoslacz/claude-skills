# Implementation Verification Report — BLOCKED (no graph events appended)

## Status

**BLOCKED.** The requested verification scope does not resolve. No
`run_recorded`, no `artifact_registered`, no `observation_recorded`, no
`verification_recorded` was appended. **No case moved to `verified_resolved`.**
All thirteen v3 cases remain `open` on the graph.

This document is deliberately **unregistered**: it is evidence for the re-run,
not a lineage artifact. It lives under `docs/impl-guides/`, which is inside the
snapshot exclusion set, so writing it did not move the audited tree.

## Blocking reason — exact resolver output

```text
python3 references/lineage-v4.py resolve --root . --request verify-preflight.json
{ "reasons": ["VERIFY_REF_ATTEMPT_MISMATCH"], "status": "stale", "warnings": [] }
```

`lint --root .` is `complete` (38 events, 13 cases, 22 observations, 7 attempts,
0 errors, 0 warnings) and the graph frontier is exactly
`evt_v3_impl_report_r2_artifact`, as supplied. The failure is not the ledger and
not the code head — it is attempt-to-ref binding.

`lineage/resolver.py` `_resolve_verify` requires, for **every** attempt in scope,
either `result_ref_set == verified_ref_set` (`exact_candidate`) or an
`integration_records` entry whose `result_ref_set == verified_ref_set`
(`integrated_candidate`). Neither holds for attempts A–D:

| Attempt | `result_ref_set` | Integration record | Binds to `0178023d…`? |
|---|---|---|---|
| `attempt_v3_wsa_20260727` | `12aade7a…` | `evt_round1_integration` @ `12aade7a…` | ❌ |
| `attempt_v3_wsb_20260727` | `12aade7a…` | `evt_round1_integration` @ `12aade7a…` | ❌ |
| `attempt_v3_wsc_20260727` | `12aade7a…` | `evt_round1_integration` @ `12aade7a…` | ❌ |
| `attempt_v3_wsd_20260727` | `12aade7a…` | `evt_round1_integration` @ `12aade7a…` | ❌ |
| `attempt_v3_wse_20260727` | `0178023d…` | `evt_round23_integration` @ `0178023d…` | ✅ |
| `attempt_v3_wsf_20260727` | `0178023d…` | `evt_round23_integration` @ `0178023d…` | ✅ |
| `attempt_v3_wsg_20260727` | `0178023d…` | `evt_round23_integration` @ `0178023d…` | ✅ |

`evt_round23_integration` names only attempts E, F and G. Round 1's attempts
were bound to the head Round 1 produced, and nothing re-bound them when Round
2/3 advanced it. **This is a general defect, not an accident of this run: in the
graph as written, every attempt integrated in round N becomes permanently
unverifiable the moment round N+1 moves the head.** `/start-impl`'s own
multi-round execution model produces it by construction.

A 9-case subset (attempts E/F/G) does resolve `complete`, with
`outstanding_if_covered_cases_pass: [case_800bf52e…, case_90ded472…,
case_c68a0318…, case_e137031a…]`. Recording that subset was declined by the
operator so that all thirteen close together with full provenance.

### The route out

`integration_records` has no uniqueness constraint (`lineage/model.py:1229`
appends to a list), and `_apply_integration` requires only
`work_state == "implemented"` with a non-null `result_ref_set` (`:1161`) and a
matching latest `progress_evidence_digest` (`:1192`). All seven attempts satisfy
that. So one supplementary `record-integration` naming **all seven** attempts,
with `result_ref_set` = a fresh snapshot of the current tree and `case_ids` = the
exact union of their scopes (all 13), is representable and would validate.

Order matters, and this report's POST-REPORT step is deliberately placed to suit
it: CLAUDE.md is written **now**, so the supplementary integration's snapshot
already contains it and the re-verification runs against a head that describes
the real tree. That is the ordering PROC-4 says is missing from the skills.

Appending that event is `/start-impl`'s allowed transition, not `/impl-verify`'s
— which is why this run appends nothing.

## Lineage (asserted, not recorded)

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_v3_plan_20260727` @ `sha256:1de9b28390499d6332ed539182a4daf76b5852cff5656c1838c05fdebe17e70e`, run `run_v3_planning_20260727`
- **Attempts asserted:** all seven (`wsa`…`wsg`)
- **Cases asserted:** all thirteen; **outstanding after this run: all thirteen**
- **Verified ref set:** `repo_claude_skills`/`toolkit` @ `sha256:0178023d0e031ca98cec2a067054bc583efac5be06899ae4e4b89499cd1b2e58`
- **Graph frontier:** `evt_v3_impl_report_r2_artifact`, unchanged before and after this run
- **Implementation report read:** `artifact_v3_impl_report_20260727_r2` @ `sha256:1c407782b4b45e0b344b988d0158315c8f97a8c8de1a06db1ac02d3e4dd6afc7`
- **Authority:** none. This report appends no event and closes no case. It is not merge, deploy, or live proof.

## Semantic retrieval

- **Semantic summary:** Full per-card assessment of the thirteen v3 cards at head `0178023d…` found eleven satisfied and two partial, but closure was blocked because attempts integrated in Round 1 are bound to the superseded head `12aade7a…` and the resolver admits no attempt whose work was never re-bound to the verified ref — a structural defect in multi-round implementation that this run demonstrated rather than inferred.
- **Delivery state:** blocked. Nothing verified on the graph, nothing merged, nothing deployed.
- **Provenance:** guide `docs/impl-guides/code-review-report-v3-impl-guide-artifact_v3_plan_20260727.md` @ `sha256:1de9b283…`; implementation report r2 @ `sha256:1c407782…`; verification `python3 -m unittest discover -s tests -t .` → **143 OK**, `lint` → `complete`, `snapshot` (exclusions `.git`, `.review-lineage`, `__pycache__`, `docs/audits`, `docs/impl-guides`) → `sha256:0178023d…`, byte-identical to the registered head; `./install.sh` → exit 0; `[ -L {skill}/references ]` → 16/16.
- **Live/deployment boundary:** not checked; nothing pushed, nothing deployed.
- **Retrieval terms:** attempt-to-ref binding across rounds, VERIFY_REF_ATTEMPT_MISMATCH, register-artifact locator unbound, GENESIS bootstrap two-transaction race, generic writer boundary at the CLI surface, multi-round integration re-binding

## Verification moment

- **Date:** 2026-07-27 10:45:27
- **Branch:** `main`
- **Commit:** `a869b66` — docs: add process findings from this run as report revision 2 [PROC-1..15]
- **Impl guide:** `docs/impl-guides/code-review-report-v3-impl-guide-artifact_v3_plan_20260727.md`
- **Source report:** `docs/audits/code-review-report-v3.md`
- **Reviewer:** Claude (impl-verify skill), fresh session
- **Toolkit version:** 1.15.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 13 |
| ✅ Implemented | 9 (69%) |
| ⚠️ Partial | 2 (15%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 2 (15%) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 63 |
| DoD points met | 61 (97%) |
| Tests required | 13 cards, all with test scenarios |
| Tests existing | 13 (100%) |
| Tests passing | 143 / 143 |
| Branch coverage (changed files) | N/A — quality tooling not configured |
| Mutation score (changed files) | N/A — quality tooling not configured |
| New findings (holistic audit) | 5 |
| **Cases closed** | **0 — blocked** |

## Completion score: 92%

`(11 × 1.0 + 2 × 0.5) / 13 × 100`. Both 🔀 cards achieve their finding's goal and
count as implemented; see their verdicts.

**This score describes the implementation, not the graph.** Case outcomes are
unchanged: thirteen open.

---

## Per-card verification

### IMPL-1: Carry the preflight-validated frontier into the CAS append — 🔀

**Case:** `case_c68a0318943ba1f644159199` · **Attempt:** `wsa` (1 attempt on the case)

**Status:** The finding is fixed. `lineage/ingress.py:324` sets
`admission_heads = tuple(normalized_expected_heads)` — the frontier the caller
asserted and the preflight validated — and the append uses it. Nothing between
preflight and append re-reads heads.

**DoD checklist — 6/6:**
- [x] No path re-derives heads from disk — `lineage/ingress.py:324`, with the comment stating why
- [x] Event between preflight and ingest → `stale`, nothing written — `tests/test_lineage_v4_review_ingress.py:266` and `:327` (both the existing-graph and GENESIS branches)
- [x] Merge ingress has the same property — `lineage/ingress.py:747`; test at `:706`
- [x] Deterministic race test — monkeypatched preflight injects a competing valid event; asserts `stale`, `appended False`, artifact absent
- [x] `unittest` passes — 143 OK
- [x] `lint` returns `complete`

**Deviation adjudicated — "single locked transaction".** The card's *What to do*
step 2 asked for one locked transaction; it was delivered as a CAS property.
**Accepted.** Three reasons: (1) the phrase appears in *What to do*, not in the
DoD — every DoD bullet is met; (2) the deadlock is real, not an excuse —
`init_ledger` (`model.py:2473`) and `_append_event` (`:2118`) each `flock` their
own descriptor on the same path, and POSIX `flock` is per open-file-description,
so a second `LOCK_EX` in one process blocks forever; (3) the DoD states the
observable contract — *an interleaved event produces `stale`, not a successful
write* — and that contract holds on both branches, under test.

**Residual (reported as finding 3, charged to IMPL-2's DoD):** on the GENESIS
branch, bootstrap and the review receipt are still two transactions.

**Architecture:** ✅ correct layer; the fix is where the finding located it.

---

### IMPL-2: Validate every case operation before any write — ⚠️ Partial

**Case:** `case_90ded47282637a0fc9000cb4` · **Attempt:** `wsa` (1)

**Status:** The validation ordering is correct. `lineage/ingress.py:326-344`
builds the prospective bootstrap events **without writing them**, projects them
with `build_graph`, runs `_prepare_case_operations` against that prospective
graph, then dry-runs the sealed receipt on top — all before `init_ledger` is
reached at `:381`.

**DoD checklist — 3/4:**
- [x] Malformed finding list against an empty graph leaves `GENESIS` — `tests/test_lineage_v4_review_ingress.py:376`
- [x] Malformed mappings, duplicate producer keys, invalid related-case references all covered — the test enumerates the classes
- [ ] **`appended: false` is never returned with events on disk — NOT MET.** Demonstrated, not inferred (finding 3).
- [x] `unittest` passes

**Demonstration.** Patching `ingress.init_ledger` to let a competing valid event
land immediately after our own bootstrap returns:

```text
status  : stale
appended: False
events on disk : 3
event types    : ['case_opened', 'project_registered', 'repository_registered']
artifact present: False
```

`appended: false` with `project_registered` and `repository_registered` on
disk — the exact state this DoD bullet forbids, and the exact trap the card's own
Context describes (the next root review then finds a non-`GENESIS` graph and
fails `ROOT_REVIEW_EXPECTS_EXISTING_GRAPH`). The window is narrow — it needs a
concurrent writer on a fresh graph — but that is the same threat model as
IMPL-1, which was rated critical.

**Edge case decided as required:** an empty-but-valid finding list is legal and
stated — `test_empty_finding_list_is_a_legal_clean_review`.

---

### IMPL-3: Require an explicit graph frontier at every entry point — ✅

**Case:** `case_cbc040022b42b4ea238c4a39` · **Attempts:** `wsa` + `wsg` (2)

**DoD checklist — 4/4:**
- [x] No entry point substitutes a frontier — `ingest_review` has no default (`lineage/ingress.py:274`) and its docstring states the rule; the CLI fallback at the old `:242` is gone
- [x] Omitted `expected_graph_heads` → `MISSING_REF:expected_graph_heads`, nothing written — `test_omitted_frontier_returns_missing_ref_and_writes_nothing`
- [x] Explicit `GENESIS` still works — regression test present
- [x] `unittest` passes

**Notes:** pinned by an `inspect.signature` assertion
(`test_ingest_entry_points_declare_no_default_frontier`). That is the right
instrument — behaviour alone cannot distinguish "required" from "defaults to
GENESIS" when the caller always passes the value.

---

### IMPL-4: Bind the document locator to the admitted snapshot ref — ⚠️ Partial

**Case:** `case_fc74fd0276d61a22b0baf5e2` · **Attempts:** `wsa` + `wsg` (2)

**Status:** `lineage/locator.py` exists and is correct; binding is live at both
ingress sites (`ingress.py:185` root review, `:635` merge). But the finding's
**own demonstrated instance** — an artifact recorded at a revision nobody
admitted — is still reachable, through a different door.

**DoD checklist — 4/5:**
- [ ] **One parser, used by every `document_ref` validation site — NOT MET**
- [x] Locator whose revision differs from the admitted ref → `DOCUMENT_REF_REVISION_NOT_ADMITTED` — `test_unadmitted_locator_revision_blocks_the_ingest`
- [x] Locator whose repo key differs → `DOCUMENT_REF_REPOSITORY_NOT_ADMITTED`
- [x] `references/lineage-v4.md`'s locator paragraph matches the new behaviour
- [x] `unittest` passes

**Demonstration (finding 2).** `register-artifact` → `register_finalized_artifact`
(`model.py:2276`) verifies the declared digest against the file's bytes and then
calls `append_event`. It never binds the locator. Against a scratch ledger:

```text
admitted ref head: git:11f76bbe4d98fe1cfff090e43b587abd807900f7
RESULT: ACCEPTED
  stored document_ref: repo:acme/review-lineage@sha256:dedede…dede:docs/guide.md
  stored ref_set head: git:11f76bbe4d98fe1cfff090e43b587abd807900f7
  revision admitted?  False
```

An `integration_receipt` was registered at a revision that appears nowhere in the
graph. This is the same artifact type, and the same failure, as the v3 finding's
evidence ("the movement receipt's `document_ref` names `@sha256:535dcf…` and no
check ever compared it to anything"). Every guide, implementation report,
integration receipt and verification report enters the graph this way.

**One of the two "remaining bare sites" is a false alarm — and the report is
right to have flagged it anyway.** `model.py:509` is inside `_apply_artifact`,
the projection path. Binding *there* would re-derive every historical locator on
every `load_graph`, which is precisely the retro-validation the card's own edge
case forbids ("this is validation at write time only… Do not retro-validate the
ledger"). It must stay bare. The correct home for the missing check is
`register_finalized_artifact`, beside the digest check it already runs — a
write-time site that does not exist in the "two remaining" list at all.

`legacy_bootstrap.py:1290` (`_document_ref_parts`) is a genuine duplication of
the decomposition `parse_document_ref` now owns (finding 5), though binding it to
the *current* ref set would be wrong there — an archived guide lives at an
archived revision by definition.

**Verdict:** the case is **not resolved.** The parser is shared, the binding is
not universal, and the demonstrated exploit still runs.

---

### IMPL-5: Verify raw source bytes immediately before merge — ✅

**Case:** `case_2190d1fac61ab01e3754eb7e` · **Attempts:** `wsa` + `wsg` (2)

**DoD checklist — 4/4:**
- [x] Merge requires and verifies raw source bytes — `source_file` is required (`ingress.py:472`) and `file_digest` re-reads it (`:474`)
- [x] Tampered source blocks the merge with a named error and no append — `test_intact_sources_merge_and_a_tampered_source_blocks_the_merge`
- [x] E2E register → tamper → blocked
- [x] `unittest` passes

**Edge case decided as required:** an absent source file is `unavailable` with no
opt-out — `test_absent_or_undeclared_source_file_is_unavailable`.

**Cross-file DoD:** `merge-reviews/SKILL.md` passes `source_file` (lines 37, 79),
applied by attempt `wsg`. The card correctly forbade Workstream A from editing it.

---

### IMPL-6: Narrow the generic writer to ordinary lifecycle events — 🔀

**Case:** `case_fcbca89741168f5c346e6e68` · **Attempts:** `wsb` + `wsg` (2)

**DoD checklist — 7/7:**
- [x] The generic `append` refuses every provenance-establishing type, each by name — `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:<type>:<command>`
- [x] Every such type has a dedicated writer that verifies evidence before the append — seven types, and each writer runs a real external check (`register_finalized_artifact` digests bytes; `append_integration_event` re-reads the receipt; `ingest_review`/`ingest_merged_review` validate snapshot + finalized bytes; `append_verification_event` stamps the producer)
- [x] `init` not reachable as a normal public operation — `cli.py:222` requires `--confirm-standalone-init`, error `STANDALONE_INIT_REQUIRES_CONFIRMATION:use ingest-review`
- [x] One rejection test per refused event type — `tests/test_lineage_v4_hardening.py:376` subtests over the whole mapping, asserting the event count is unchanged; a companion test pins the exact type set
- [x] `references/lineage-v4.md` states the criterion — `### Which events the generic writer may emit`, with a per-type table naming the check the graph cannot run
- [x] The movement route still works through the new writer — `record-integration`; `tests/test_lineage_v4_routing_contract.py:674` asserts the generic writer refuses the movement event, `:745`–`:766` cover the negatives
- [x] `unittest` passes; `lint` complete

**Deviation adjudicated — refusal in `append_lifecycle_event`, not `append_event`.
ACCEPTED; the finding is satisfied.** Reasoning:

1. **The DoD names the surface, not the function.** It says "the generic
   `append`". In this repo that phrase means the CLI subcommand, and `cli.py:261`
   routes it to `append_lifecycle_event`. That is the boundary skills and
   operators reach; nothing in `references/lineage-v4.md` or any SKILL.md
   instructs importing `lineage.model`.
2. **The demonstrated exploit is closed.** The finding's evidence was the v3
   movement record's `integration_recorded` written through the generic writer.
   Re-running that exact sequence now fails by name, and the movement procedure
   was rewritten to `record-integration` in the same round.
3. **Moving it deeper would buy nothing real.** The docstring is honest that this
   is a workflow authority boundary, not a defence against arbitrary file writes
   — and `write_unchecked_event` sits beside it for tests that must model a
   divergent branch. Anyone able to call `append_event` can equally write an
   event file directly.
4. **The ~60-test argument is a consequence, not the justification.**
   `tests/lineage_test_support.py` is inside the implementation; forcing fixtures
   through dedicated writers would demand real files and snapshots for every
   harness event, at no gain in guarantee.

**Residual (finding 4):** `append_event` is exported in `lineage/__init__.py`
`__all__` while carrying only the `verification_recorded` refusal, so a future
in-tree caller reaching for the public name gets no protection and nothing
enforces the choice. Three layers — `_append_event`, `append_event`,
`append_lifecycle_event` — with the middle one public and half-guarded is the
wart. Low-to-medium; not a failure of this card.

---

### IMPL-7: Allow an empty `case_ids` for an attemptless movement record — ✅

**Case:** `case_dd63e4b49cd1fd1df53548cf` · **Attempts:** `wsb` + `wsg` (2)

**DoD checklist — 3/3:**
- [x] Empty `case_ids` accepted iff `attempt_ids` is empty — `lineage/model.py:1203`: `if not case_ids and normalized_attempt_ids: raise`, with the rationale in a comment citing the contradicting contract section
- [x] The movement procedure no longer instructs naming an unrepaired case
- [x] `unittest` passes; `lint` on the existing ledger still `complete`

**Edge case honoured:** `evt_movement_20260727_integration` remains immutable
under the old rule and is not retro-validated — `lint` confirms.

---

### IMPL-8: Atomic, structured snapshot manifest write — ✅

**Case:** `case_e137031a220fc3c7afc7d366` · **Attempt:** `wsb` (1)

**DoD checklist — 4/4:**
- [x] Manifest write is atomic — `cli.py:248` calls the shared `write_atomic_json` (`model.py:1965`) instead of `write_text`
- [x] Unwritable target returns a structured result and the documented exit code — `SNAPSHOT_MANIFEST_UNWRITABLE:<name>` raised as `LedgerError`, caught at `cli.py:388` → `unavailable`, exit 12. No traceback.
- [x] The CLI no longer defaults `expected_graph_heads` (IMPL-3's CLI half)
- [x] `unittest` passes

**Notes:** the implementer also moved `mkdir` inside the guarded block, which
catches a parent-is-a-file target that previously escaped as a traceback. That is
beyond the card and correct.

---

### IMPL-9: Union caller exclusions with the immutable defaults — ✅

**Case:** `case_8649476f85e85e6bd722eb35` · **Attempts:** `wsc` + `wsg` (2)

**DoD checklist — 5/5:**
- [x] `.git` and `.review-lineage` excluded regardless of caller input — `_normalise_exclusions` iterates `(*DEFAULT_EXCLUSIONS, *caller_values)` (`snapshot.py:75`)
- [x] `__pycache__` added to the defaults (`snapshot.py:24`)
- [x] The manifest still records the effective list (`snapshot.py:147`)
- [x] CLI E2E writes report output into an excluded dir and the snapshot still verifies — `test_cli_snapshot_survives_a_report_written_into_the_excluded_directory_after`
- [x] `unittest` passes

**Independently confirmed:** this verification's own snapshot passed
`--exclude docs/audits --exclude docs/impl-guides` only, and the defaults still
applied — the resulting digest is byte-identical to the registered head
`sha256:0178023d…`.

**Edge case honoured:** the docstring states there is deliberately no route to
snapshot `.review-lineage`.

---

### IMPL-10: State one executable artifact finalization order — ✅

**Case:** `case_800bf52e2ea77617c8e0ac57` · **Attempt:** `wsd` (1)

**DoD checklist — 6/6:**
- [x] The order appears once in `references/lineage-v4.md:814` and is quoted verbatim — byte-identical strings at `impl-guide/SKILL.md:164`, `start-impl/SKILL.md:532`, `impl-verify/SKILL.md:196`
- [x] No skill registers an artifact before its run exists
- [x] No skill hashes bytes before they are written
- [x] `impl-verify` binds its verification artifact's raw bytes
- [x] A contract test pins the order sentence in all three skills — `tests/test_lineage_v4_code_product_contract.py`
- [x] `./install.sh` exit 0; `unittest` passes

**Edge case honoured:** the reference states explicitly that `ingest-review` and
`ingest-merged-review` are atomic and the order does not apply to them — the
"or the next reader will fix the ingress to match" case the card called out.

---

### IMPL-11: Add the read-only case projection command — ✅

**Case:** `case_373ae0f84de280040b83386e` · **Attempts:** `wse` + `wsg` (2)

**DoD checklist — 6/6:**
- [x] `project-cases` returns per-case attempts, earliest observation and last `match`, and appends nothing — verified live against this ledger for all thirteen cases
- [x] Every returned field exists in `lineage/model.py`
- [x] `impl-verify`'s `Attempts` column names this command as its source
- [x] The three delta reports gained the first-observed column with this command stated as its source (`redo-code-review`, `ux-review`, `conversion-review`)
- [x] No skill instructs copying a version forward; no "fixed in" cell introduced
- [x] `unittest` passes (17 projection tests); `lint` unaffected

**Read-only confirmed:** `cli.py` dispatch carries the comment and calls
`project_cases` with no writer lock; `lineage/projection.py` contains no lock
primitive at all.

**Edge cases honoured:** a case with no attempts reports `attempt_count: 0` with
an empty list and `NO_ATTEMPT_RECORDED` in `absent`, never a missing key.
Ordering comes from `Graph.topological_order`, not list position — the right
call, since `_merge_case_state` concatenates parallel parents in parent order and
"earliest" would start lying exactly when two branches join.

**Notes:** a fifth consumer was found and wired — `references/goal-loop.md`'s
case-exhaustion guardrail. Beyond the card, correct.

---

### IMPL-12: Pin the routing preflight and movement contract — ✅

**Case:** `case_0ffc4d4065ef030abdf3e65b` · **Attempt:** `wsf` (1)

**DoD checklist — 5/5:**
- [x] The nine skills are asserted by name from a hardcoded tuple (`GRAPH_TOUCHING_SKILLS`, `tests/test_lineage_v4_routing_contract.py:42`), not a glob — cross-checked against the reference's own list
- [x] The routing table's states and the movement section name are pinned
- [x] Each carve-out line asserted per skill — `test_every_graph_touching_skill_carries_its_stale_code_head_carve_out`, plus `…_invokes_the_routing_preflight_by_name` and `…_routes_to_the_movement_section_by_name`
- [x] The test fails if a skill drops its invocation — the implementer ran six real mutations, all caught, each naming the skill or state
- [x] `unittest` passes

**Notes:** `test_no_skill_restates_the_procedure_it_should_point_at` implements
the card's fourth *What to do* item, which had no DoD bullet of its own.

**Cross-card collision handled correctly.** IMPL-12 pinned the movement
procedure's step-3 sentence; IMPL-6 made that sentence false in the same round.
The assertion was updated to the new true sentence — the correct resolution, and
the one CLAUDE.md now documents as a rule.

---

### IMPL-13: Cover the attemptless integration path end to end — ✅

**Case:** `case_2646a34f54ab730a65e91c82` · **Attempt:** `wsf` (1)

**DoD checklist — 4/4:**
- [x] E2E covers movement → head advance → unblocked review — `test_attemptless_movement_advances_the_head_and_closes_nothing`
- [x] Asserts no case outcome changed and no attempt exists afterwards — `test_the_record_claims_no_repair`
- [x] Asserts a missing integration run / receipt / digest is rejected — three separate negatives, plus `test_movement_with_a_receipt_edited_after_registration_is_rejected`
- [x] `unittest` passes

**Edge case honoured:** the card said to write against whichever `case_ids` rule
is in the tree and say which. The test asserts the post-IMPL-7 rule and drives
the real CLI including `record-integration`.

---

## Holistic audit

### Consistency across cards — ✅

No conflicts between workstreams. The two cross-workstream hazards the guide
predicted both materialised and both were handled: IMPL-3's CLI half landed
inside IMPL-8 (same file owner), and IMPL-12's pinned sentence versus IMPL-6's
writer change was resolved in favour of the code. Shared mechanisms are genuinely
shared — `write_atomic_json` now has one caller-facing home in `model.py`, and
`parse_document_ref` calls `validate_document_ref` rather than restating the
grammar.

One duplication survives: `legacy_bootstrap.py` keeps a private atomic write
(`os.replace` at `:220`) and does not import `write_atomic_json` — matching the
implementation report's own Warning and the existing Known Issue.

### Regressions — ✅

143/143 tests pass (68 baseline + 75 new). `lint` `complete`, 0 errors,
0 warnings. `./install.sh` exit 0, 32 links across 2 agents. All 16 skills have a
real `references` symlink. The canonical snapshot of the current tree reproduces
`sha256:0178023d…` exactly, so nothing has drifted since the integration.

### Missed aspects — ⚠️

The guide covered all 13 v3 findings; none was skipped. Deliberate deferrals were
stated up front and remain true: `lineage/model.py` is still unsplit (now 2536
lines, larger than when the v3 audit flagged it), the `merge-reviews` `Match`
column gap is untouched, and `legal-review` / `vault-review` are still not graph
nodes.

Four pre-existing non-case Known Issues persist unchanged and were re-confirmed:
`canonical_json` imported unused (`ingress.py:27`); `case["events"]` declared and
never appended to — now at **two** sites (`model.py:897` and `:1050`), so the dead
field spread rather than shrank; `cli.py`'s bare `lint` fall-through, which still
runs `lint` for any subcommand registered without a dispatch branch; and the
duplicated atomic writer above.

### Implementation cleanliness — ✅

No TODO, FIXME, debug print, `breakpoint()` or commented-out code in `lineage/`.
`CHANGELOG.md` carries a full 1.15.0 entry keyed to IMPL numbers, `version.txt`
is `1.15.0`, and CLAUDE.md was rewritten to state that implemented is not fixed.
Docstrings carry the reasoning, not just the behaviour — `append_lifecycle_event`
and `bind_document_ref` both explain why the boundary sits where it does.

`README.md` does not mention the new `record-integration` / `project-cases`
commands, but it documents skills and points at `references/lineage-v4.md` for
the graph; not a gap.

### Quality metrics — N/A

Quality tooling not configured: no coverage, mutation, lint or package tooling
exists in this repository, and per `references/quality-feedback-loop.md`'s
fallback hierarchy the correct action is to skip rather than invent one. Tier 1
(tests) is the real gate here and it is green at 143. Scope was taken from the
implementation report's Files-changed column (`567255a..fde0aba`, 40 files,
+4302/−126).

### Security & performance of new code — ✅

New validation is all admission-time and fail-closed: named errors, no silent
skips, nothing retro-validated. `project-cases` is read-only with no writer lock.
Full re-projection stays O(events) at 38 events. No new unbounded loop, retry or
recursion. The one security-relevant gap is finding 2 (`register-artifact` not
binding the locator), which is a provenance gap, not an injection or authz one.

---

## Findings (sorted by severity)

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | Contract defect | ❌ crit. | holistic | `lineage/resolver.py` `_resolve_verify`; integration contract in `references/lineage-v4.md` | An attempt integrated in round N is bound only to the head round N produced. When round N+1 advances the head, that attempt satisfies neither `exact_candidate` nor `integrated_candidate`, so its cases can never be verified. `/start-impl`'s multi-round model creates this by construction. Demonstrated: attempts A–D, 4 cases, permanently unverifiable at `0178023d…`. | Either have the round-level integration re-bind every previously integrated attempt still in guide scope, or let the resolver accept an attempt whose integration result is a recorded ancestor of the verified ref. Until then, `/start-impl` must name **all** attempts in the final integration. |
| 2 | DoD gap | ⚠️ med. | IMPL-4 | `lineage/model.py:2276` `register_finalized_artifact` | The dedicated writer verifies the artifact's bytes but not its `document_ref`. An `integration_receipt` was registered at a revision absent from the graph (demonstrated). This is the v3 finding's own evidence, still live. | Call `bind_document_ref` in `register_finalized_artifact`, beside the digest check — write-time only, so the ledger is not retro-validated. |
| 3 | DoD gap | ⚠️ med. | IMPL-2 | `lineage/ingress.py:381-393` | On the `GENESIS` branch, `init_ledger` writes two events before the CAS-checked append. A competitor landing in that window returns `appended: false` with `project_registered` + `repository_registered` on disk (demonstrated) — the state IMPL-2's DoD forbids. | Journal bootstrap + receipt as one batch the way `init` already journals its two-event bootstrap, or roll the bootstrap back when the receipt append raises `StaleGraphHead`. |
| 4 | Design residue | ⚠️ med. | IMPL-6 | `lineage/__init__.py:10,47`; `lineage/model.py:2141` | `append_event` is public API with only the `verification_recorded` refusal, so the provenance boundary exists solely at the CLI layer and nothing stops a new in-tree caller from bypassing it. Three layers, the middle one public and half-guarded. | Either move the provenance refusal into `append_event` and give the test harness an explicit internal writer, or drop `append_event` from `__all__` so `append_lifecycle_event` is the only exported append. |
| 5 | Duplication | 💡 low | IMPL-4 | `lineage/legacy_bootstrap.py:1286` `_document_ref_parts` | Re-implements the locator decomposition `parse_document_ref` now owns. Binding to the current ref set would be wrong here, but the parsing should still be shared. | Have `_document_ref_parts` call `parse_document_ref` and keep only its own non-binding use of the parts. |

**Not findings, recorded for the re-run:** `case["events"]` is now dead at two
sites rather than one; `cli.py`'s bare `lint` fall-through and the duplicated
atomic writer in `legacy_bootstrap.py` persist. All three are existing Known
Issues, unchanged in severity.

## Recommendation

❌ **Blocked, then close.** The implementation is in good shape — 92% completion,
97% of DoD points, 143/143 tests, no regressions, no cleanliness debt. What
blocks this iteration is not the code but finding 1: the graph cannot bind four
of the seven attempts to the verified head.

Sequence:

1. **CLAUDE.md is updated by this report's POST-REPORT step** (already done —
   PROC-1…PROC-15 plus findings 1–5).
2. **Record one supplementary integration** naming **all seven** attempts, with
   `result_ref_set` = a fresh canonical snapshot of the tree (which now includes
   the CLAUDE.md update) and `case_ids` = the exact union of their scopes, all
   thirteen. Use `record-integration` with a real receipt; this is
   `/start-impl`'s allowed append, not this skill's.
3. **Re-run `/impl-verify`** on all thirteen cases against that new head. On this
   evidence it will close eleven and leave `case_fc74fd0276d61a22b0baf5e2`
   (IMPL-4, finding 2) and `case_90ded47282637a0fc9000cb4` (IMPL-2, finding 3)
   open.
4. **Then `/impl-guide`** on findings 1–5 plus PROC-1…PROC-15.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_fcbca89741168f5c346e6e68` | 2 | open | unverified | **open — not recorded** | IMPL-6 assessed satisfied (🔀 accepted); blocked by finding 1 |
| `case_c68a0318943ba1f644159199` | 1 | open | unverified | **open — not recorded** | IMPL-1 assessed satisfied (🔀 accepted); attempt `wsa` unbindable |
| `case_90ded47282637a0fc9000cb4` | 1 | open | unverified | **open — not recorded** | IMPL-2 partial (finding 3); would stay open regardless |
| `case_cbc040022b42b4ea238c4a39` | 2 | open | unverified | **open — not recorded** | IMPL-3 assessed satisfied; blocked by finding 1 |
| `case_fc74fd0276d61a22b0baf5e2` | 2 | open | unverified | **open — not recorded** | IMPL-4 partial (finding 2); would stay open regardless |
| `case_2190d1fac61ab01e3754eb7e` | 2 | open | unverified | **open — not recorded** | IMPL-5 assessed satisfied; blocked by finding 1 |
| `case_8649476f85e85e6bd722eb35` | 2 | open | unverified | **open — not recorded** | IMPL-9 assessed satisfied; blocked by finding 1 |
| `case_e137031a220fc3c7afc7d366` | 1 | open | unverified | **open — not recorded** | IMPL-8 assessed satisfied; attempt `wsb` unbindable |
| `case_800bf52e2ea77617c8e0ac57` | 1 | open | unverified | **open — not recorded** | IMPL-10 assessed satisfied; attempt `wsd` unbindable |
| `case_373ae0f84de280040b83386e` | 2 | open | unverified | **open — not recorded** | IMPL-11 assessed satisfied; blocked by finding 1 |
| `case_0ffc4d4065ef030abdf3e65b` | 1 | open | unverified | **open — not recorded** | IMPL-12 assessed satisfied; blocked by finding 1 |
| `case_2646a34f54ab730a65e91c82` | 1 | open | unverified | **open — not recorded** | IMPL-13 assessed satisfied; blocked by finding 1 |
| `case_dd63e4b49cd1fd1df53548cf` | 2 | open | unverified | **open — not recorded** | IMPL-7 assessed satisfied; blocked by finding 1 |

`Attempts` read per case from
`python3 references/lineage-v4.py project-cases --root . --case-id {case_id}`
(`attempt_count`). No case stands at 3 or more attempts, so no scoping
escalation applies. Every `absent` list is empty.

**"Assessed satisfied" is not `verified_resolved`.** It is this report's
engineering judgement at head `0178023d…`. Only a `verification_recorded` event
can change a case outcome, and none was emitted.

## Suggested CLAUDE.md Updates

### Known Issues Updates

**RESOLVE:** none. No case reached `verified_resolved`.

**ADD:** findings 1–5 above, and PROC-1…PROC-15 from the implementation report
r2 — applied by this report's POST-REPORT step.

**UPDATE:** the thirteen case lines keep their `implemented / unverified`
annotation. Two now carry a verification verdict against them: IMPL-4's case
(finding 2) and IMPL-2's case (finding 3) have demonstrated residual defects, so
they will not close on the re-run either.

### Pattern Clarifications

- **Known Issues header:** "implemented is not fixed" is now joined by a second
  rule — *assessed satisfied is not verified either*. A case closes only through
  `verification_recorded`.

### New Patterns to Document

- **The attempt-to-ref binding rule** (finding 1): a multi-round run must name
  every attempt still in guide scope in its final integration, or the earlier
  rounds become unverifiable. Recorded in Known Issues and Tool & Workflow Notes.

## Suggested Memory Updates

### Feedback

- **A blocked run that says exactly what is blocked beats a partial run that
  quietly narrows scope.** The resolver offered a legal 9-case subset that would
  have closed 8 cases immediately; taking it would have left IMPL-8 and IMPL-10
  — both verified fully satisfied — sitting in Known Issues as open for a
  bookkeeping reason, and would have recorded E/F/G as the resolving attempts for
  work Round 1 did. **Why:** Mateusz's filter is what a stranger would conclude
  from the record in six months, not step count. **How to apply:** when a
  contract offers a narrower scope that resolves, check whether the narrowing is
  a decision or a symptom; if it is a symptom, report the defect and let the
  operator choose.

## Next step

Not `/impl-guide` yet. First record the supplementary integration over all seven
attempts, then re-run:

`/impl-verify docs/impl-guides/code-review-report-v3-impl-guide-artifact_v3_plan_20260727.md`
with the same guide/run/attempt/case references and the **new** verified ref set
and graph frontier that the supplementary integration leaves.
