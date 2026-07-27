# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_v3_plan_20260727` @ `sha256:1de9b28390499d6332ed539182a4daf76b5852cff5656c1838c05fdebe17e70e`, run `run_v3_planning_20260727` / all seven attempts (`wsa`…`wsg`) / all thirteen cases; guide scope 13; outstanding after this run: `case_90ded47282637a0fc9000cb4`, `case_fc74fd0276d61a22b0baf5e2`, `case_8649476f85e85e6bd722eb35`
- **Verification run / artifact:** `run_v3_verification_20260727` / `artifact_v3_verify_report_20260727`
- **Verified ref set:** `repo_claude_skills`/`toolkit` @ `sha256:7ae66e02de5099fa96abf007ba6545a480c6f0d376c5d83e3c4937d419dc406f`
- **Graph frontier:** `evt_movement_cmdverify_20260727_integration` before the verify events
- **Implementation report:** `artifact_v3_impl_report_20260727_r2` @ `sha256:1c407782b4b45e0b344b988d0158315c8f97a8c8de1a06db1ac02d3e4dd6afc7`
- **Authority:** only this report's passed `verification_recorded` event may set listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Reviewer independence — read this before the outcomes

**I authored part of the code I am verifying.** Unblocking this verification
required four fixes in this session: the partial-root warning routing, the
per-skill surfacing line, the snapshot exclusion matcher, and the head-chain
carry-forward in the verify resolver. Three consequences, stated so they can be
discounted:

1. **`case_8649476f85e85e6bd722eb35` is partly my code.** Its `__pycache__` half
   was inert until I repaired `_is_excluded`. I record it `unresolved` below, and
   the reason is a contract rule rather than my judgement — but an independent
   reviewer should still re-derive that call.
2. **The resolver change is what makes this run possible at all.** Without
   `_heads_carried_into`, four attempts bind to no head and nothing closes. I
   found that defect, fixed it, and am now using it. It is tested from both
   sides, including a `revert` case that must still refuse.
3. **The remaining ten verdicts are independent.** Those cards were implemented
   in a prior session by other agents, and nothing I changed touches them.

This does not weaken the two `unresolved` verdicts — both are demonstrated by
execution against code I did not write, and both are findings *against* the
implementation, which is the direction bias does not run.

## Semantic retrieval
- **Semantic summary:** Verification of the thirteen v3 cards at head `7ae66e02…` closed ten cases and left three open on demonstrated residuals — a bootstrap that is still two transactions on the `GENESIS` branch, `register-artifact` still binding an artifact's bytes but not its locator, and a snapshot-exclusion case whose defect is gone but was completed by an attemptless movement rather than by either attempt.
- **Delivery state:** partial. Ten cases `verified_resolved`; three `open`. This report's checks passed on the listed cases; it does not mean merged, pushed, or deployed.
- **Provenance:** guide `docs/impl-guides/code-review-report-v3-impl-guide-artifact_v3_plan_20260727.md` @ `sha256:1de9b283…`; implementation report r2 @ `sha256:1c407782…`; verification `python3 -m unittest discover -s tests -t .` → **157 OK**, `lint` → `complete`, `snapshot` + `verify-snapshot` → `complete` at 109 files / 0 bytecode, `./install.sh` → exit 0, `[ -L {skill}/references ]` → 16/16, plus two executed probes recorded below.
- **Live/deployment boundary:** committed on local `main`, **not pushed, not deployed, not live-verified.**
- **Retrieval terms:** lineage graph admission hardening, dedicated provenance writer at the CLI boundary, GENESIS bootstrap two-transaction race, register-artifact locator unbound, movement never stands in for work, head-chain carry-forward

## Verification moment
- **Date:** 2026-07-27
- **Branch:** `main`
- **Impl guide:** `docs/impl-guides/code-review-report-v3-impl-guide-artifact_v3_plan_20260727.md`
- **Source report:** `docs/audits/code-review-report-v3.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.16.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 13 |
| ✅ Implemented | 9 (69%) |
| ⚠️ Partial | 2 (15%) |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 2 (15%) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 63 |
| DoD points met | 62 (98%) |
| Tests required | 13 cards, all with test scenarios |
| Tests existing | 13 (100%) |
| Tests passing | 157 / 157 |
| Branch coverage (changed files) | N/A — quality tooling not configured |
| Mutation score (changed files) | N/A — quality tooling not configured |
| New findings (holistic audit) | 3 |
| **Cases resolved** | **10 of 13** |

## Completion score: 92%

`(11 × 1.0 + 2 × 0.5) / 13 × 100`. Both 🔀 cards achieve their finding's goal.

**The score describes the implementation; the case outcomes describe the graph.**
They differ deliberately: `case_8649476f` counts as implemented and still does
not close.

---

## Per-card verification

### IMPL-1: Carry the preflight-validated frontier into the CAS append — 🔀 → `resolved`

**Case:** `case_c68a0318943ba1f644159199` · 1 attempt (`wsa`), `unverified`

`lineage/ingress.py:324` sets `admission_heads = tuple(normalized_expected_heads)`
— the frontier the caller asserted and the preflight validated. Nothing between
preflight and append re-reads heads.

**DoD 6/6:** no path re-derives heads (`:324`); an interleaved event yields
`stale` with nothing written, on **both** branches
(`test_event_appended_between_preflight_and_ingest_is_stale`,
`test_graph_initialized_between_preflight_and_genesis_ingest_is_stale`); merge
path has the same property (`:747`, test at `:706`); deterministic race test
exists; suite passes; `lint` complete.

**Deviation adjudicated — "single locked transaction". ACCEPTED.** It appears in
the card's *What to do*, not its DoD, and every DoD bullet holds. The deadlock is
real, not an excuse: POSIX `flock` is per open-file-description, so `init_ledger`
and `_append_event` taking their own descriptors means a second `LOCK_EX` on the
same path in one process blocks forever. The DoD states the observable contract —
an interleaved event produces `stale`, not a successful write — and that holds
under test.

---

### IMPL-2: Validate every case operation before any write — ⚠️ → `unresolved`

**Case:** `case_90ded47282637a0fc9000cb4` · 1 attempt (`wsa`), `unverified`

Ordering is correct: `lineage/ingress.py:326-344` builds the prospective
bootstrap events **without writing them**, projects them with `build_graph`, runs
`_prepare_case_operations` against that projection and dry-runs the sealed
receipt — all before `init_ledger` is reached at `:381`.

**DoD 3/4.** The failing bullet is *"`appended: false` is never returned with
events on disk"*. Demonstrated, not inferred — patching `ingress.init_ledger` so
a competing valid event lands immediately after our own bootstrap:

```text
status  : stale
appended: False
events on disk : 3
event types    : ['case_opened', 'project_registered', 'repository_registered']
```

`appended: false` with `project_registered` and `repository_registered` on disk —
the exact state the bullet forbids and the exact trap the card's Context
describes (the next root review then finds a non-`GENESIS` graph and fails
`ROOT_REVIEW_EXPECTS_EXISTING_GRAPH`). Narrow — it needs a concurrent writer on a
fresh graph — but that is IMPL-1's threat model, rated critical.

**Fix:** journal bootstrap + receipt as one batch the way `init` already journals
its two-event bootstrap, or roll the bootstrap back when the receipt append
raises `StaleGraphHead`.

---

### IMPL-3: Require an explicit graph frontier at every entry point — ✅ → `resolved`

**Case:** `case_cbc040022b42b4ea238c4a39` · 2 attempts (`wsa`, `wsg`)

**DoD 4/4.** `ingest_review` has no default (`ingress.py:274`) and its docstring
states why; the CLI fallback is gone; omission returns
`MISSING_REF:expected_graph_heads` with nothing written; explicit `GENESIS` still
works. Pinned by `inspect.signature` — the right instrument, since behaviour
alone cannot distinguish "required" from "defaults to GENESIS" when the caller
always passes a value.

---

### IMPL-4: Bind the document locator to the admitted snapshot ref — ⚠️ → `unresolved`

**Case:** `case_fc74fd0276d61a22b0baf5e2` · 2 attempts (`wsa`, `wsg`)

`lineage/locator.py` exists and binding is live at both ingress sites
(`:185` root review, `:635` merge), with named errors and tests. **DoD 4/5** —
the failing bullet is *"One parser, used by every `document_ref` validation
site"*, and the reason matters more than the count.

**The two "remaining bare sites" in the implementation report are the wrong
target.** `model.py:509` sits inside `_apply_artifact`, the projection path;
binding there would re-derive every historical locator on every `load_graph` —
precisely the retro-validation the card's own edge case forbids. **It must stay
bare.** `legacy_bootstrap.py:1286` duplicates the decomposition but binding it to
the *current* ref set would be wrong too: an archived guide lives at an archived
revision by definition.

**The real gap is a third site nobody listed.** `register_finalized_artifact`
(`model.py:2276`) verifies the artifact's bytes and never its locator:

```text
admitted ref head: git:11f76bbe4d98fe1cfff090e43b587abd807900f7
RESULT: ACCEPTED
  stored document_ref: repo:acme/review-lineage@sha256:dedede…dede:docs/guide.md
  revision admitted?  False
```

An `integration_receipt` registered at a revision absent from the graph — the
same artifact type and the same failure as the v3 finding's own evidence ("the
movement receipt's `document_ref` names `@sha256:535dcf…` and no check ever
compared it to anything"). Every guide, implementation report, integration
receipt and verification report enters the graph this way.

**Fix:** call `bind_document_ref` in `register_finalized_artifact`, beside the
digest check — write-time only, so the ledger is never retro-validated.

---

### IMPL-5: Verify raw source bytes immediately before merge — ✅ → `resolved`

**Case:** `case_2190d1fac61ab01e3754eb7e` · 2 attempts (`wsa`, `wsg`)

**DoD 4/4.** `source_file` required (`ingress.py:472`), `file_digest` re-reads it
(`:474`), tampering blocks with a named error and no append, E2E present. Edge
case decided as required: an absent source file is `unavailable`, no opt-out.
The cross-file DoD landed in `merge-reviews/SKILL.md` via attempt `wsg` — the
card correctly forbade Workstream A from editing it.

---

### IMPL-6: Narrow the generic writer to ordinary lifecycle events — 🔀 → `resolved`

**Case:** `case_fcbca89741168f5c346e6e68` · 2 attempts (`wsb`, `wsg`)

**DoD 7/7.** `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:<type>:<command>` for
every provenance type; each has a writer running a real external check
(`register_finalized_artifact` digests bytes, `append_integration_event` re-reads
the receipt, the two ingresses validate snapshot + finalized bytes,
`append_verification_event` stamps the producer); `init` behind
`--confirm-standalone-init`; one rejection test per type via subtests over the
whole mapping, asserting the event count is unchanged; the criterion stated in
`references/lineage-v4.md` with a per-type table; movement route runs through
`record-integration` with negatives.

**Deviation adjudicated — refusal in `append_lifecycle_event`, not
`append_event`. ACCEPTED.**

1. The DoD names *"the generic `append`"*, which in this repo is the CLI
   subcommand; `cli.py:261` routes it to `append_lifecycle_event`. No skill or
   contract instructs importing `lineage.model`.
2. The demonstrated exploit is closed — the v3 movement record's
   `integration_recorded` through the generic writer now fails by name.
3. Moving it deeper buys no real guarantee: the docstring is honest that this is
   a workflow boundary, `write_unchecked_event` sits beside it, and anyone able
   to call `append_event` can write an event file directly.
4. The ~60-test argument is a consequence, not the justification.
   `tests/lineage_test_support.py` is inside the implementation.

**Residual, reported as a finding rather than a blocker:** `append_event` stays
exported in `__all__` with only the verification refusal, so the boundary is
CLI-only and nothing stops a new in-tree caller from bypassing it.

---

### IMPL-7: Allow an empty `case_ids` for an attemptless movement record — ✅ → `resolved`

**Case:** `case_dd63e4b49cd1fd1df53548cf` · 2 attempts (`wsb`, `wsg`)

**DoD 3/3.** `model.py:1203` — `if not case_ids and normalized_attempt_ids: raise`
— with the rationale in a comment citing the contradicting contract section. The
movement procedure no longer instructs naming an unrepaired case.
`evt_movement_20260727_integration` stays immutable under the old rule and is not
retro-validated; `lint` confirms. **Exercised for real four times this session**
— every movement record appended today carries `case_ids: []`.

---

### IMPL-8: Atomic, structured snapshot manifest write — ✅ → `resolved`

**Case:** `case_e137031a220fc3c7afc7d366` · 1 attempt (`wsb`)

**DoD 4/4.** `cli.py:248` calls the shared `write_atomic_json`;
`SNAPSHOT_MANIFEST_UNWRITABLE:<name>` surfaces as `LedgerError` → `unavailable`,
exit 12, no traceback; the CLI no longer defaults `expected_graph_heads`.
Beyond the card and correct: `mkdir` moved inside the guarded block, catching a
parent-is-a-file target that previously escaped as a traceback.

---

### IMPL-9: Union caller exclusions with the immutable defaults — ✅ implemented → `unresolved`

**Case:** `case_8649476f85e85e6bd722eb35` · 2 attempts (`wsc`, `wsg`)

**This is the one card whose implementation status and case outcome diverge, and
the divergence is the point.**

At the verified ref the defect is **gone**. `_normalise_exclusions` unions
`(*DEFAULT_EXCLUSIONS, *caller_values)`; `.git` and `.review-lineage` survive any
caller input; `__pycache__` now excludes at any depth; the manifest records the
effective list; the CLI E2E passes.

But the second half was **not delivered by either attempt.** As integrated,
`_is_excluded` matched by path prefix, so a bare name only ever matched at the
repository root while Python writes bytecode inside each package. The head this
verification was originally asked to pin, `sha256:0178023d…`, is 134 files of
which **26 are `.pyc`** — it moved whenever the suite ran under a different
runner, which is how one `pytest` run broke `verify-snapshot` against a head
nobody had touched. The repair landed through an **attemptless movement record**
in this session.

`references/lineage-v4.md` is explicit: a movement *"must never stand in for
work… Where the movement was somebody's hand-made repair, the honest record is
still this event plus a real attempt and verification afterwards."* Closing this
case on movement-delivered code is exactly that substitution. **`unresolved`.**

**Route to closure:** one attempt scoped to this case at the current head, then
verify. The engineering work is already done; what is missing is the record that
somebody attempted it.

---

### IMPL-10: State one executable artifact finalization order — ✅ → `resolved`

**Case:** `case_800bf52e2ea77617c8e0ac57` · 1 attempt (`wsd`)

**DoD 6/6.** The order appears once at `references/lineage-v4.md:814` and
byte-identically at `impl-guide/SKILL.md:164`, `start-impl/SKILL.md:532`,
`impl-verify/SKILL.md:196`; no skill registers before its run or hashes before
its bytes; `impl-verify` binds raw bytes; a contract test pins it; `install.sh`
clean. Edge case honoured — the reference states explicitly that the two atomic
ingresses are exempt.

**Executed four times in this session** — every movement receipt today followed
run → `register-artifact` → dependent event, and every one completed.

---

### IMPL-11: Add the read-only case projection command — ✅ → `resolved`

**Case:** `case_373ae0f84de280040b83386e` · 2 attempts (`wse`, `wsg`)

**DoD 6/6.** `project-cases` returns per-case attempts, earliest observation and
last `match`, appends nothing, takes no writer lock; the `Attempts` column names
it; the three delta reports gained the first-observed column; no carry-forward
introduced; 17 projection tests. Edge cases honoured: a case with no attempts
reports `attempt_count: 0` with `NO_ATTEMPT_RECORDED`, never a missing key;
ordering comes from `Graph.topological_order`, not list position.

**Used as the source for this report's `Attempts` column** — all thirteen cases
read through it, every `absent` list empty.

---

### IMPL-12: Pin the routing preflight and movement contract — ✅ → `resolved`

**Case:** `case_0ffc4d4065ef030abdf3e65b` · 1 attempt (`wsf`)

**DoD 5/5.** Nine skills asserted from a hardcoded tuple cross-checked against
the reference's own list; routing table states and the movement section pinned;
carve-out asserted per skill; six real mutations by the implementer, all caught.

**Earned its keep again this session:** the same file's assertions caught the
collision when a writer change made a pinned sentence false, and the new
partial-root assertion — added in the same shape — caught a dropped surfacing
line naming the exact skill.

---

### IMPL-13: Cover the attemptless integration path end to end — ✅ → `resolved`

**Case:** `case_2646a34f54ab730a65e91c82` · 1 attempt (`wsf`)

**DoD 4/4.** E2E covers movement → head advance → unblocked review; asserts no
case outcome changed and no attempt exists; three negatives plus a
receipt-edited-after-registration case. Written against the post-IMPL-7 rule and
says so.

**Validated against reality four times today** — every movement this session
matched the path this test asserts, including `case_ids: []` and zero attempts
created.

---

## Holistic audit

### Consistency across cards — ✅

No conflicts. Both predicted cross-workstream hazards were handled: IMPL-3's CLI
half inside IMPL-8, and IMPL-12's pinned sentence versus IMPL-6's writer change
resolved in favour of the code. Shared mechanisms are genuinely shared.
`legacy_bootstrap.py` keeps a private atomic write (`os.replace` at `:220`) — the
one surviving duplication, matching the implementation report's own warning.

### Regressions — ✅

157/157 tests (68 baseline + 89 added across the guide and this session).
`lint` `complete`, 0 errors, 0 warnings. `./install.sh` exit 0. 16/16 skill
`references` symlinks. `verify-snapshot` `complete` against the verified head.

### Missed aspects — ⚠️

All 13 findings became cards; none skipped. Deliberate deferrals hold and remain
true: `lineage/model.py` unsplit (now 2536 lines), the `merge-reviews` `Match`
column gap untouched, `legal-review` / `vault-review` still not graph nodes.
Three pre-existing non-case issues persist: `canonical_json` imported unused
(`ingress.py:27`); `case["events"]` declared and never appended — now at **two**
sites (`model.py:897`, `:1050`), so the dead field spread; `cli.py`'s bare `lint`
fall-through.

### Implementation cleanliness — ✅

No TODO, FIXME, debug print or commented-out code in `lineage/`. `CHANGELOG.md`
carries full 1.15.0 and 1.16.0 entries keyed to IMPL numbers; `version.txt` is
`1.16.0`. Docstrings carry reasoning, not just behaviour.

### Quality metrics — N/A

No coverage, mutation, lint or package tooling exists; per
`references/quality-feedback-loop.md` the correct action is to skip rather than
invent one. Tier 1 is the real gate and is green at 157. Every fix made in this
session carries its own mutation check, each of which failed the guarding test
when reverted.

### Security & performance of new code — ✅

New validation is admission-time and fail-closed. `project-cases` is read-only
with no writer lock. Re-projection stays O(events) at 47 events. No new unbounded
loop, retry or recursion. The one security-relevant gap is finding 1
(`register-artifact` not binding the locator) — a provenance gap, not injection
or authz.

---

## Findings (sorted by severity)

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | DoD gap | ⚠️ med. | IMPL-4 | `lineage/model.py:2276` | `register_finalized_artifact` verifies the artifact's bytes but not its `document_ref`, so an artifact can be registered at a revision absent from the graph (demonstrated). This is the v3 finding's own evidence, still live. | Call `bind_document_ref` beside the digest check — write-time only, so the ledger is not retro-validated. |
| 2 | DoD gap | ⚠️ med. | IMPL-2 | `lineage/ingress.py:381-393` | On the `GENESIS` branch, `init_ledger` writes two events before the CAS-checked append; a competitor in that window returns `appended: false` with bootstrap events on disk (demonstrated). | Journal bootstrap + receipt as one batch, or roll the bootstrap back when the receipt append raises `StaleGraphHead`. |
| 3 | Design residue | ⚠️ med. | IMPL-6 | `lineage/__init__.py:10,47`; `lineage/model.py:2141` | `append_event` is public API with only the `verification_recorded` refusal, so the provenance boundary is CLI-only and nothing stops a new in-tree caller bypassing it. | Move the refusal into `append_event` with an explicit internal writer for the test harness, or drop `append_event` from `__all__`. |

**Also recorded, not findings against this guide:** `case_8649476f` needs one
attempt to close (its engineering work is done — see IMPL-9);
`legacy_bootstrap.py:1286` duplicates the locator decomposition;
`case["events"]` is dead at two sites.

## Recommendation

⚠️ **Requires fixes — 3 findings.** The implementation is sound: 92% completion,
98% of DoD points, 157/157 tests, no regressions, no cleanliness debt. Ten cases
close on this evidence. Three findings become the next iteration, and one of the
three open cases (`case_8649476f`) needs only an attempt, not a repair.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_c68a0318943ba1f644159199` | 1 | persists→fixed | verified | `verified_resolved` | IMPL-1 DoD 6/6; race tests on both branches |
| `case_90ded47282637a0fc9000cb4` | 1 | persists | failed | `open` | Finding 2 — demonstrated `GENESIS` two-transaction race |
| `case_cbc040022b42b4ea238c4a39` | 2 | persists→fixed | verified | `verified_resolved` | IMPL-3 DoD 4/4; `inspect.signature` assertion |
| `case_fc74fd0276d61a22b0baf5e2` | 2 | persists | failed | `open` | Finding 1 — demonstrated unbound locator in `register-artifact` |
| `case_2190d1fac61ab01e3754eb7e` | 2 | persists→fixed | verified | `verified_resolved` | IMPL-5 DoD 4/4; tamper-blocks-merge E2E |
| `case_8649476f85e85e6bd722eb35` | 2 | persists | failed | `open` | IMPL-9 — defect gone at the verified ref, but completed by an attemptless movement; a movement never stands in for work |
| `case_e137031a220fc3c7afc7d366` | 1 | persists→fixed | verified | `verified_resolved` | IMPL-8 DoD 4/4; structured `SNAPSHOT_MANIFEST_UNWRITABLE`, exit 12 |
| `case_800bf52e2ea77617c8e0ac57` | 1 | persists→fixed | verified | `verified_resolved` | IMPL-10 DoD 6/6; order executed four times this session |
| `case_fcbca89741168f5c346e6e68` | 2 | persists→fixed | verified | `verified_resolved` | IMPL-6 DoD 7/7; deviation accepted, exploit closed |
| `case_373ae0f84de280040b83386e` | 2 | persists→fixed | verified | `verified_resolved` | IMPL-11 DoD 6/6; this report's `Attempts` column is its output |
| `case_0ffc4d4065ef030abdf3e65b` | 1 | persists→fixed | verified | `verified_resolved` | IMPL-12 DoD 5/5; caught a real collision again this session |
| `case_2646a34f54ab730a65e91c82` | 1 | persists→fixed | verified | `verified_resolved` | IMPL-13 DoD 4/4; path exercised for real four times today |
| `case_dd63e4b49cd1fd1df53548cf` | 2 | persists→fixed | verified | `verified_resolved` | IMPL-7 DoD 3/3; `case_ids: []` used four times today |

`Attempts` read per case from
`python3 references/lineage-v4.py project-cases --root . --case-id {case_id}`
(`attempt_count`). No case stands at 3 or more attempts, so no scoping
escalation applies; every `absent` list is empty.

Aggregate outcome **`partial`**: ten `resolved`, three `unresolved`. `unresolved`
maps to canonical case evidence `failed`; those three cases stay `open`.

## Suggested CLAUDE.md Updates

### Known Issues Updates

**RESOLVE and remove:** the ten `verified_resolved` cases above.
**KEEP with the verification verdict:** `case_90ded472…`, `case_fc74fd02…`,
`case_8649476f…`.
**ADD:** findings 1–3.

### Pattern Clarifications

- **Known Issues header:** "implemented is not fixed" now has a companion —
  *a repair delivered by a movement record is still not fixed on the graph.*
  `case_8649476f` is the worked example.

### New Patterns to Document

- **Verification may correct its own earlier verdict.** IMPL-9 was assessed ✅ in
  the blocked run and demoted on re-examination. The report is the record; the
  event is the authority.

## Suggested Memory Updates

### Feedback

- **When a lineage rule seems to demand a new record, check first whether the
  ledger already contains the fact.** The blocked run concluded that four
  attempts needed a supplementary integration naming all seven; the graph had
  already recorded the head chain `21604f70 → 12aade7a → 0178023d`, and the
  resolver simply was not reading it. Writing that integration would have put a
  permanent, misleading provenance claim in an append-only ledger to work around
  a read bug. **Why:** the operator's test is what a stranger would conclude from
  the record in six months. **How to apply:** before appending anything to
  compensate for a refusal, ask which recorded fact the refusal failed to read.

## Next step

`/impl-guide` on this exact verification artifact for findings 1–3 plus
`PROC-1…PROC-15`, then `/start-impl`. `case_8649476f85e85e6bd722eb35` needs an
attempt over already-written code, not a repair.
