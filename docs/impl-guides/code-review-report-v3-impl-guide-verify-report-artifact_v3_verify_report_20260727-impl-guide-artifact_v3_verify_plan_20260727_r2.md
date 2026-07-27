# Implementation Guide — v3 verification residuals

**Supersedes** `artifact_v3_verify_plan_20260727`
@ `sha256:ef519f259afc7f74bdb6eca3b58634af0121374bcc1dbe9a8c8d7fac2880c7a7`, which
stays registered and immutable. This revision adds
`## Process findings from generating this guide` — eight defects in the toolkit
that running `/impl-guide` from this repository against this repository
demonstrated — and corrects one claim in `## Scope` that r1 overstated. **The four
cards are unchanged.**

- **Source:** `docs/impl-guides/code-review-report-v3-impl-guide-verify-report-artifact_v3_verify_report_20260727.md`
- **Generated:** 2026-07-27
- **Severity filter:** low (all findings; 1 critical, 3 medium)
- **Toolkit version:** 1.16.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A
- **Planning run / guide artifact:** `run_v3_verify_planning_20260727` / `artifact_v3_verify_plan_20260727_r2`, superseding `artifact_v3_verify_plan_20260727`
- **Based on:** source artifact `artifact_v3_verify_report_20260727` @ `sha256:bb20aaf7105e0219e3c3570c0359a7ef30da7239bec8628f655f173108034f81`, produced by `run_v3_verification_20260727`, at exact ref set `repo_claude_skills`/`toolkit` @ `sha256:7ae66e02de5099fa96abf007ba6545a480c6f0d376c5d83e3c4937d419dc406f`; graph frontier at planning `evt_ff1be9d7d4e2ef6b84960def`
- **Cases:** `case_90ded47282637a0fc9000cb4`, `case_fc74fd0276d61a22b0baf5e2`, `case_8b8803ac6f63ef2cfee25bde`, `case_8649476f85e85e6bd722eb35` — each card below names exactly one, with its own hypothesis.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Four cards closing the residuals the v3 verification demonstrated at head `7ae66e02…` — a `GENESIS` bootstrap that is still two transactions, an artifact registration that binds bytes but not its locator, a provenance boundary that exists only because callers happen to pick the guarded name, and one case whose engineering work is already done and whose only missing piece is the attempt record the contract requires — plus eight caseless process findings this planning run itself demonstrated, headed by `ingest-findings` admitting a report at exactly one frontier while the ledger already holds the head chain that would admit it at any.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/impl-guides/code-review-report-v3-impl-guide-verify-report-artifact_v3_verify_report_20260727.md` at `sha256:7ae66e02de5099fa96abf007ba6545a480c6f0d376c5d83e3c4937d419dc406f`
- **Retrieval terms:** GENESIS bootstrap two-transaction race, journalled initialization batch, register-artifact locator binding, write-time only never retro-validate, package surface provenance boundary, attempt over already-written code, movement never stands in for work, ingest-findings single-frontier window, guide cannot open its own cases

---

## Scope — what this guide does not plan, and why

**`PROC-1…PROC-15` are not in this guide. The graph refused to admit them, and
that refusal is itself a defect — `GUIDE-1` below.**

They live in `artifact_v3_impl_report_20260727_r2`
@ `sha256:1c407782b4b45e0b344b988d0158315c8f97a8c8de1a06db1ac02d3e4dd6afc7`,
which is registered at ref `sha256:0178023d…`. `ingest-findings` was run against
it with all fifteen rows and returned:

```text
{"status": "stale", "appended": false, "reasons": ["STALE_CODE_HEAD:artifact.ref_set"]}
```

`ingest_findings` (`lineage/ingress.py:323`) requires the observing artifact's
own ref set to equal `current_refs`, and the head has since moved
`0178023d → 817dbaff → 21e3ba4d → 7ae66e02`. This is not the routing carve-out:
recording a movement would push `current_refs` *further* forward and make the
refusal permanent for this report too, which is why no movement was recorded
during planning.

**Correcting r1.** The first revision of this guide argued the refusal was also
*substantively* right, because `PROC-5`'s code half is already fixed at the
current head. That argument does not hold, and the contract says so directly:
`references/lineage-v4.md` > *Boundary — what a partial bootstrap never does*
states that every case starts `open`, **"including one whose defect the same
report describes as already fixed in the working tree — the fix has no attempt,
so the graph has no record of receiving it."** On this graph `open` means *no
attempt has been recorded as receiving this*, not *present in the current tree*;
deciding presence is `impl-verify`'s job. So the merit defence was wrong and only
the mechanics stand — and the mechanics are the bug.

**The evidence the refusal did not read.** The ledger holds every head move as
`expected_head_set → result_ref_set`, and `heads_carried_into`
(`lineage/model.py:87`) already walks those edges backwards — it was added this
same session to unblock `/impl-verify` from the identical failure shape. Run
against this graph it answers the question directly:

```text
manual_hotfix 8a1d389e → 535dcf54 → 21604f70 → (cherry_pick) 12aade7a
  → 0178023d → 817dbaff → 21e3ba4d → 7ae66e02
impl report ref carried into current head?: True
```

The fact needed to admit those fifteen rows is already in the ledger. Two
functions written in the same session disagree about whether to read it.

**Route to planning them — the short one.** Not a full re-review.
`/start-impl` on this guide produces an `implementation_report`, which **is** in
`CASE_OPENING_ARTIFACT_TYPES` and will be registered at the head its own run
produced — current at that moment. It must reproduce `GUIDE-1…8` below, and
whichever `PROC-` rows it confirms still true at that head, as **rows in its own
findings table**, and run `ingest-findings` against itself immediately. That
opens them all as cases in the one frontier where the window is open, and the
next `/impl-guide` plans them — `GUIDE-1` first, after which the window stops
being one frontier wide.

`/redo-code-review` against `artifact_code_review_20260727_v3` remains worth
running afterwards for coverage the pipeline never observed, but it is no longer
the only way through.

---

## The digest convention this guide uses

`PROC-8` is unfixed — `hypothesis_digest` and `root_cause_digest` have no defined
input anywhere in the toolkit. So that `/start-impl` can reproduce these rather
than invent a second convention, each card states its digest input explicitly:

```text
hypothesis_digest = sha256(canonical_json({"case_id": <case_id>, "hypothesis": <the Hypothesis line, verbatim>}))
root_cause_digest = sha256(canonical_json({"case_id": <case_id>, "root_cause":  <the Root cause line, verbatim>}))
hypothesis_id     = "hyp_" + hypothesis_digest.removeprefix("sha256:")[:16]
```

using `lineage.model.sha256`. **This is a guide-local convention, not a contract
change** — the contract still does not define one, and the next guide is free to
state a different one until it does.

**One card per workstream, therefore one attempt per card.** `PROC-1` and
`PROC-2` are also unfixed: an attempt is per repair strategy, `impl-guide` emits
hypotheses per card, and `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` compares digests
across attempts sharing any case — so one attempt spanning several cards makes a
single failure burn the hypothesis for every card that worked. This guide is laid
out so the two units coincide and the question does not arise. Do not merge
cards into a shared attempt to save a round.

---

## IMPLEMENTATION CARDS

### IMPL-1: Make the `GENESIS` ingest one transaction

**Source:** verification report#finding 2
**Case ID:** `case_90ded47282637a0fc9000cb4`
**Hypothesis ID:** `hyp_0616ff3c9cf112c2` — `sha256:0616ff3c9cf112c236a0eadda6d017cde469f44a9cb791d87322a5693d37fafa`
**Root cause digest:** `sha256:3b24e47555d0bd6429c33326db910fa059ac57d321774f3ad6879ebf9b10aa52`
**Source artifact:** `artifact_v3_verify_report_20260727` at `sha256:7ae66e02…`
**Severity/Priority:** critical
**Workstream:** A — ingress bootstrap atomicity
**Model:** opus

**Hypothesis:** The GENESIS ingest leaves its own bootstrap events on disk because init_ledger and the receipt append are two independently-locked transactions; making the bootstrap and the receipt one journalled batch, under the writer lock init_ledger already holds, removes the window without a second lock acquisition.

**Root cause:** ingest_review calls init_ledger, which durably writes project_registered and repository_registered and then releases the writer lock, and only afterwards appends the review receipt under a fresh CAS precondition, so any event landing in that window makes the receipt append raise StaleGraphHead while the two bootstrap events stay committed.

#### Context

The v3 round already fixed the *ordering* half of this case and the verification
confirmed it: `lineage/ingress.py:471-489` builds the prospective bootstrap
events without writing them, projects them with `build_graph`, prepares the case
operations against that projection, and dry-runs the sealed receipt — all before
`init_ledger` is reached at `:529`. A malformed finding list can no longer leave
anything behind.

What survives is the *transaction* half, and the verification demonstrated it by
patching `ingress.init_ledger` so a competing valid event lands immediately after
our bootstrap:

```text
status  : stale
appended: False
events on disk : 3
event types    : ['case_opened', 'project_registered', 'repository_registered']
```

`init_ledger` (`lineage/model.py:2623`) durably writes its two events and
releases the writer lock; `append_event` at `ingress.py:539` then re-acquires it
and asserts `append_heads == (repository_event["event_id"],)`. Between those two
lock acquisitions any competitor turns our own bootstrap into orphaned state, and
the next root review against that repository then fails
`ROOT_REVIEW_EXPECTS_EXISTING_GRAPH` — the trap the case was opened for.

#### What to do

1. Make the bootstrap and the review receipt one durable batch. `init_ledger`
   already does exactly this for its own two events: it writes a
   `review-lineage/v4-initialization` transaction through `write_atomic_json` to
   `initialization_transaction_path()` and then replays it with
   `_recover_initialization_locked` — all while holding the writer lock. Extend
   that batch to carry the receipt as a third event rather than building a
   second mechanism beside it.
2. `recover-init` must finish a three-event batch the same way it finishes a
   two-event one, and `_initialization_inputs_match` must still reject a
   recovery whose inputs disagree with the caller's.
3. Keep the existing dry-run at `ingress.py:522-524`. It is what makes the batch
   safe to journal: the receipt is proven applicable before anything is durable.

**Do not** try to hold one lock across `init_ledger` and `append_event` from
`ingest_review`. POSIX `flock` is per open-file-description and both take their
own descriptor on the same path, so a second `LOCK_EX` in one process blocks
forever. This was adjudicated during IMPL-1's verification; rediscovering it
costs a hang, not an error.

**The rollback alternative is harder than it reads.** Deleting the two bootstrap
event files on `StaleGraphHead` is only safe while the ledger still contains
exactly our two events and nothing has descended from them — and establishing
that requires the writer lock, which puts you back on the deadlock above. If you
take this route anyway, say in the code why the deletion is safe against the
competitor whose event caused the `StaleGraphHead` in the first place.

#### Scope
- Files: `lineage/ingress.py`, `lineage/model.py`
- Tests: `tests/test_lineage_v4_review_ingress.py`, `tests/test_lineage_v4_bootstrap.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] On the `GENESIS` branch, this ingress never returns `appended: false` with events **it wrote** still on disk — restated deliberately from the v3 card, which said "with events on disk" and is unachievable as literally written: a competitor who wins the race leaves *their own* complete, valid graph behind, and that is a correct outcome, not a leak
- [ ] The demonstrated race is a test: a valid competing event landing between the bootstrap and the receipt leaves either a complete ingest or an untouched `GENESIS`, never a project/repository pair with no review
- [ ] A crash between journal write and replay is recoverable through `recover-init`, and the recovered graph is the complete three-event batch
- [ ] The existing ordering guarantees still hold — malformed findings against an empty graph leave `graph_heads` at `GENESIS`
- [ ] `python3 -m unittest discover -s tests -t .` passes (baseline: 164)

#### Edge cases
- A non-`GENESIS` ingest must be untouched: there is no bootstrap to batch, and `append_heads = admission_heads` stays the caller's validated frontier (`ingress.py:538`).
- An existing two-event journal written by the old code must still recover as two events; do not make the new shape mandatory for a batch already on disk.
- `LEDGER_ALREADY_INITIALIZED` must still surface as `stale`, not `invalid` (`ingress.py:549-551`).

#### Test scenarios
- **Integration:** competitor appends immediately after our bootstrap would have been written → assert the event set on disk is either exactly the complete ingest or exactly the competitor's, never a bootstrap-only pair.
- **Integration:** kill after the journal is durable and before replay → `recover-init` completes the same three events; `lint` returns `complete`.
- **Regression:** the existing malformed-findings-at-`GENESIS` tests still pass unchanged.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2 (file exclusivity on `lineage/model.py`, not a logical dependency)

---

### IMPL-2: Bind the locator when an artifact is registered

**Source:** verification report#finding 1
**Case ID:** `case_fc74fd0276d61a22b0baf5e2`
**Hypothesis ID:** `hyp_c43a3e84161c919f` — `sha256:c43a3e84161c919fe2755cb307483ff807cee075a002d2395f7a11b926a085f2`
**Root cause digest:** `sha256:f00ac09e7f249ce06d7ad0419ef35b2974fc3082685135118fc12d02ca0c68e2`
**Source artifact:** `artifact_v3_verify_report_20260727` at `sha256:7ae66e02…`
**Severity/Priority:** medium
**Workstream:** B — artifact admission
**Model:** opus

**Hypothesis:** register_finalized_artifact accepts an artifact at a revision the graph never admitted because it verifies bytes and not the locator; calling bind_document_ref beside the digest check, against the event's own declared ref_set and the graph's registered repository keys, closes it write-time only and leaves _apply_artifact bare.

**Root cause:** Locator binding was added at the two ingress preflights only, and register_finalized_artifact — the path every guide, implementation report, integration receipt and verification report enters by — was never in that list, so _apply_artifact's syntax-only validate_document_ref is the only check those artifacts ever receive.

#### Context

`lineage/locator.py` exists and binding is live at both ingress sites
(`ingress.py:185` root review, `:635` merge). The v3 round then chased the wrong
two remaining sites, and the verification says so explicitly — read that before
starting:

- `lineage/model.py:606` (`_apply_artifact`) **must stay bare.** It is the
  projection path, so binding there re-derives every historical locator on every
  `load_graph`. That is the retro-validation `locator.py`'s own docstring
  forbids, and IMPL-4 forbade it before that.
- `lineage/legacy_bootstrap.py:1286` must not bind to the *current* ref set
  either: an archived guide lives at an archived revision by definition.

The real gap is a third site nobody listed. `register_finalized_artifact`
(`lineage/model.py:2445`) verifies the artifact's bytes against
`content_digest` and appends — it never looks at `document_ref`. Demonstrated:

```text
admitted ref head: git:11f76bbe4d98fe1cfff090e43b587abd807900f7
RESULT: ACCEPTED
  stored document_ref: repo:acme/review-lineage@sha256:dedede…dede:docs/guide.md
  revision admitted?  False
```

Every guide, implementation report, integration receipt and verification report
enters the graph through this function — including this guide.

#### What to do

1. In `register_finalized_artifact`, call `bind_document_ref` beside the existing
   digest check, before the `append_event`. Write-time only.
2. Bind against the **event payload's own declared `ref_set`**, with
   `repo_keys_by_repo_id` built from the loaded graph's registered repositories.
   That is the binding that is correct for every caller, including the movement
   receipt: a receipt is registered *before* the integration advances the head,
   so its declared ref set is the revision it will produce, and its locator names
   that same revision. Binding against `graph.current_refs` instead would break
   the movement flow — check that path before choosing.
3. Give the failure a named error consistent with the two existing sites, so it
   surfaces as a structured status rather than a traceback.

Follow the call shape already used at `ingress.py:185`.

#### Scope
- Files: `lineage/model.py`
- Tests: `tests/test_lineage_v4_validation.py` (or the file that already covers artifact registration)
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `register-artifact` refuses an artifact whose `document_ref` revision is absent from its declared ref set, with a named error and no event appended
- [ ] The refusal is a test built from the demonstrated probe above — an `integration_receipt` at a fabricated revision
- [ ] `_apply_artifact` still calls only the bare syntax check, and a test pins that a ledger containing a historical locator still loads (no retro-validation)
- [ ] The movement-receipt flow still works end to end: `register-artifact` then `record-integration` at a head the graph has not yet reached
- [ ] `python3 -m unittest discover -s tests -t .` passes (baseline: 164)

#### Edge cases
- An artifact whose ref set names a repository the graph does not know: `bind_document_ref` raises `DOCUMENT_REF_REPOSITORY_NOT_ADMITTED`; confirm that surfaces as `invalid`, not a traceback.
- Multi-component repositories: the locator grammar carries no component, so binding fixes repository + revision only. Do not invent a component check — `locator.py`'s docstring explains why it cannot exist yet.
- `legacy` artifacts registered during a cutover: verify this path is either not reached or explicitly exempt, and say which.

#### Test scenarios
- **Unit:** valid locator at an admitted revision → accepted; same artifact with the revision mutated → named error, event count unchanged.
- **Integration:** full movement sequence — run → `register-artifact` (receipt at the prospective head) → `record-integration` → head advances.
- **Regression:** load a graph containing an artifact registered before this check existed; assert it still projects.

#### Dependencies
- Blocked by: IMPL-1 (file exclusivity on `lineage/model.py` only — no logical dependency; it is in Round 2 for that reason alone)
- Blocks: nothing

---

### IMPL-3: Stop advertising the unguarded writer on the package surface

**Source:** verification report#finding 3
**Case ID:** `case_8b8803ac6f63ef2cfee25bde`
**Hypothesis ID:** `hyp_5d25dcd129e38380` — `sha256:5d25dcd129e3838049d3247662dd1254667f3e7a890e449b6a7d938165f2befd`
**Root cause digest:** `sha256:df5568675ee189e5407b26bf984d1c464fcf8e52d27783162eaa03fcc4722147`
**Source artifact:** `artifact_v3_verify_report_20260727` at `sha256:7ae66e02…`
**Severity/Priority:** medium
**Workstream:** C — package boundary
**Model:** sonnet

**Hypothesis:** The provenance boundary is bypassable in-tree because lineage/__init__.py re-exports append_event, which carries only the verification refusal; removing that name from the package import list and from __all__ makes append_lifecycle_event the only writer reachable from the package surface and forces any bypass to be an explicit reach into lineage.model.

**Root cause:** The refusal set was placed in append_lifecycle_event, which is correct because the CLI append routes there, but the package surface still advertises the underlying append_event, so the boundary is a property of which name a caller happens to pick rather than of the module's public API.

#### Context

IMPL-6 put the `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER` refusal set in
`append_lifecycle_event` (`lineage/model.py:2345`), and the verification accepted
that placement: the CLI's `append` routes there (`cli.py:261`), and moving the
refusal deeper buys no real guarantee while `write_unchecked_event` sits beside
it.

What it did not accept is the leftover. `lineage/__init__.py` imports
`append_event` at `:10` and lists it in `__all__` at `:48`, carrying only the
`verification_recorded` refusal. So `lineage.append_event` is advertised public
API that bypasses the provenance boundary, and a new in-tree caller reaching for
the obvious name gets the unguarded writer without ever making a choice.

Take the second of the two options the finding offers. The first — moving the
refusal into `append_event` with a separate internal writer for the harness — was
already adjudicated as buying no real guarantee, and it would touch roughly sixty
tests for that non-guarantee.

#### What to do

1. Remove `append_event` from `lineage/__init__.py`: **both** the import at `:10`
   and the `__all__` entry at `:48`. `__all__` alone controls only `import *`;
   the name stays bound in the package namespace unless the import goes too, and
   removing just the list entry would leave the hole open while looking closed.
2. Leave `lineage/model.py` alone. `append_event` stays where it is and keeps its
   verification refusal — this card changes what the package *offers*, not what
   the module contains.
3. Update `append_event`'s docstring so it says the boundary is now also a
   packaging fact: reaching it requires importing from `lineage.model`, which is
   an explicit step inside the implementation.

Verified before writing this card: every current caller imports from
`lineage.model`, not from `lineage` — six test modules and `lineage/ingress.py`.
Nothing breaks.

#### Scope
- Files: `lineage/__init__.py`, `lineage/model.py` (docstring only)
- Tests: `tests/test_lineage_v4_routing_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `lineage.__all__` does not contain `append_event`, and `import lineage; lineage.append_event` raises `AttributeError`
- [ ] `append_lifecycle_event` is still exported and is the only generic writer on the package surface
- [ ] A test pins the property, not the line: every name in `lineage.__all__` that appends events either carries the full `PROVENANCE_EVENT_WRITERS` refusal set or is a dedicated writer. A test that only asserts one absent string will pass again the moment somebody re-exports a third writer
- [ ] `python3 -m unittest discover -s tests -t .` passes (baseline: 164)

#### Edge cases
- `write_unchecked_event` is not exported today and must not become exported by this change.
- The dedicated writers (`append_integration_event`, `append_verification_event`, `register_finalized_artifact`) stay exported — they each run the check the graph cannot.

#### Test scenarios
- **Unit:** `assertNotIn("append_event", lineage.__all__)` plus `assertFalse(hasattr(lineage, "append_event"))`.
- **Unit:** the property test above, driven from `PROVENANCE_EVENT_WRITERS` so it fails when a new unguarded writer is exported.
- **Regression:** the full suite, since every test module imports from `lineage.model`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Record the attempt the exclusion repair never had

**Source:** verification report#IMPL-9 (`Route to closure`)
**Case ID:** `case_8649476f85e85e6bd722eb35`
**Hypothesis ID:** `hyp_2aa197620402eb91` — `sha256:2aa197620402eb910abaf3a68cac23a7dd0aa29409e847c1835550a590a461bb`
**Root cause digest:** `sha256:7779f11a09c60549b60851e75d3c3b82afa9744f741dd102af5c25dea9692881`
**Source artifact:** `artifact_v3_verify_report_20260727` at `sha256:7ae66e02…`
**Severity/Priority:** medium
**Workstream:** D — lineage record only
**Model:** opus

**Hypothesis:** The case cannot close because the graph holds no attempt for the repair that actually removed the defect; opening one attempt at the current head that states the depth-matching root cause and re-derives every IMPL-9 DoD bullet against the existing code supplies the missing record without any code change.

**Root cause:** The union half was delivered by attempts wsc and wsg, but the second half — _is_excluded matching by path prefix, so a bare exclusion name matched only at the repository root while Python writes bytecode inside each package — was repaired by an attemptless movement record, and references/lineage-v4.md forbids a movement from standing in for work.

#### Context

**This card changes no source code. That is the card, not an omission.**

At the verified ref the defect is gone. `_normalise_exclusions` unions
`(*DEFAULT_EXCLUSIONS, *caller_values)` (`lineage/snapshot.py:81`); `.git` and
`.review-lineage` survive any caller input; a bare name is a directory *kind* and
excludes at any depth; the manifest records the effective list. Three tests
already pin it —
`test_default_snapshot_exclusions_protect_the_ledger_and_bytecode`,
`test_a_path_exclusion_stays_a_location_and_a_bare_name_is_a_kind`, and
`test_caller_exclusions_union_with_immutable_defaults_instead_of_replacing_them`
in `tests/test_lineage_v4_validation.py`.

The case is `open` for a reason that is about the record, not the code. Attempts
`wsc` and `wsg` delivered the union half. The depth half — `_is_excluded` matched
by path prefix, so `__pycache__` in `DEFAULT_EXCLUSIONS` was inert everywhere
Python actually writes bytecode, and the audited head carried 26 `.pyc` files —
arrived through an **attemptless movement record**.
`references/lineage-v4.md` is explicit that a movement *"must never stand in for
work… Where the movement was somebody's hand-made repair, the honest record is
still this event plus a real attempt and verification afterwards."*

So the graph is missing one thing: an attempt that states what was wrong and
demonstrates that it is not wrong any more.

#### What to do

1. Open one `attempt_started` scoped to `case_8649476f85e85e6bd722eb35` alone, at
   the current head, carrying the hypothesis and root-cause digests above.
2. Re-derive each IMPL-9 DoD bullet against the code as it stands and write the
   evidence document the attempt's `evidence_digest` covers. Run the three named
   tests and a `snapshot` of this repository; record the file count and the
   bytecode count (the audited head was 134 files of which 26 were `.pyc`; the
   verification measured 109 / 0).
3. Add the one test the movement never brought: nothing currently asserts that
   the *manifest's* recorded exclusion list and the *matcher's* behaviour agree
   for a bare name nested several levels deep. If, on reading, you find that
   property already covered by the three tests above, say so in the evidence
   document and add nothing — a redundant test is worse than an honest sentence.
4. Progress the attempt to `implemented` and let the round integration carry it.

**If you find yourself editing `lineage/snapshot.py`, stop and re-read this
card.** The defect is gone. An "improvement" here would be a change nobody
observed a need for, and it would make the attempt a repair of something that
was not broken — which is the opposite of what this card exists to record.

**Anti-loop constraint.** This case already carries two attempts and the guard
compares digests across attempts sharing a case. The prior values are
`wsc` hypothesis `sha256:59ada164…` / root cause `sha256:791f66ff…`, and
`wsg` hypothesis `sha256:419db5fd…` / root cause `sha256:0d37d53a…`. The digests
above differ because the root cause genuinely differs — prefix matching, not
replace-not-union. Do not re-salt them to get past the guard; if the guard fires,
the hypothesis is wrong, not the digest.

#### Scope
- Files: none
- New files: one evidence document under `docs/impl-guides/`
- Tests: `tests/test_lineage_v4_validation.py` — only if step 3 finds a genuine gap
- Dependencies: none

#### Definition of Done
- [ ] An `attempt_started` exists for `case_8649476f85e85e6bd722eb35` at the current head, with the digests above, and `project-cases --case-id case_8649476f85e85e6bd722eb35` reports `attempt_count: 3`
- [ ] The evidence document re-derives all five IMPL-9 DoD bullets against the current code, each with the command run and its output
- [ ] `snapshot` of this repository reports zero `.pyc` entries, with the number stated
- [ ] Either one new test covering the nested-bare-name property, or a written statement in the evidence document that the three existing tests already cover it
- [ ] `lineage/snapshot.py` is unchanged by this attempt — verifiable in the diff
- [ ] `python3 -m unittest discover -s tests -t .` passes (baseline: 164)

#### Edge cases
- The attempt lands no source bytes, so it must be attached to the round integration the other cards produce (`PROC-14`: attempts open after the previous round's integration, and this one needs a head advance to be carried forward).
- If `attempt_started` is refused by `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`, do not adjust the digests — report it. It would mean the stated root cause matches a prior attempt's, and that is a finding about this guide.

#### Test scenarios
- **Integration:** `project-cases --root . --case-id case_8649476f85e85e6bd722eb35` before and after; assert `attempt_count` moves 2 → 3 and the new attempt's digests are the ones above.
- **Regression:** full suite unchanged; `lint` returns `complete`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: ingress bootstrap atomicity** — IMPL-1 — files: `lineage/ingress.py`, `lineage/model.py`, `tests/test_lineage_v4_review_ingress.py`, `tests/test_lineage_v4_bootstrap.py` — complexity: L — model: opus
- **Agent 2 — Workstream C: package boundary** — IMPL-3 — files: `lineage/__init__.py`, `tests/test_lineage_v4_routing_contract.py` — complexity: S — model: sonnet
- **Agent 3 — Workstream D: lineage record only** — IMPL-4 — files: none; one new evidence document under `docs/impl-guides/` — complexity: S — model: opus

`lineage/model.py` is owned by **A** in Round 1. IMPL-3's docstring edit to
`append_event` is inside that file — A applies it from C's report, or it lands in
Round 2 with IMPL-2. C does not edit `lineage/model.py`.

### Round 2 (after Round 1 integration)
- **Agent 4 — Workstream B: artifact admission** — IMPL-2 — files: `lineage/model.py`, `tests/test_lineage_v4_validation.py` — requires: Round 1 integration (file exclusivity on `lineage/model.py`, not a logical dependency) — complexity: M — model: opus

### Round 3 (sequential) — Integration
- Full suite, `lint`, `snapshot` + `verify-snapshot`, `./install.sh`, the 16 `references` symlink check; then CLAUDE.md, `version.txt` and `CHANGELOG.md` **before** the final snapshot (`PROC-4`), then the round integration record.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 3 parallel | IMPL-1, IMPL-3, IMPL-4 | L, S, S | opus, sonnet, opus | none |
| 2 | 1 | IMPL-2 | M | opus | Round 1 integration |
| 3 | 1 sequential | integration | S | opus | Round 2 |

---

## Process findings from generating this guide — for `/start-impl`

`/impl-guide` was run from this repository against this repository, so the
toolkit was again both the tool and the subject. Everything below is a defect the
planning run **demonstrated** — something it hit, worked around, or had to invent
because no skill or contract stated it. They are **not cards and not cases**: a
`guide` cannot open a case (`ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide`), and that
boundary is right — a plan states intent nobody observed against code.

**This table is written in admission-ready shape on purpose.** Its columns are
exactly the four `review_case_fingerprint` normalizes over
(`{type, severity, location, problem}`), so the receiving artifact reproduces the
rows rather than paraphrasing them. `GUIDE-` keys are report-local; the producer
key is the receiving artifact's own `<artifact_id>:finding-<n>`. Paraphrasing
changes the fingerprint and opens a duplicate case — that is `GUIDE-3`, and it is
the reason `PROC-1…15` are still outside the graph.

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| GUIDE-1 | Design defect | critical | `lineage/ingress.py:323`; `lineage/model.py:1124` | `ingest-findings` admits a registered report's findings only while that report's own ref set still equals `current_refs`, so the mechanism whose commit message reads "a registered report can open cases at any frontier" works at exactly one frontier — and every pipeline step moves the head. Demonstrated: fifteen rows from `artifact_v3_impl_report_20260727_r2` refused `STALE_CODE_HEAD:artifact.ref_set`, while `heads_carried_into` returns `True` for that same ref against the current head. The gate sits at both layers: the ingress check and `_apply_observation`, which `_apply_case_operations` calls at `model.py:841`. | Share the carry-forward rule the ledger already holds — admit when the artifact's ref set is carried into `current_refs`, keep refusing one that is not. `revert`/`rollback`/`override` already stop the walk. Relaxing is replay-safe: every ledger that loads today still loads. |
| GUIDE-2 | Contract gap | critical | `lineage/model.py` `CASE_OPENING_ARTIFACT_TYPES`; `impl-guide/SKILL.md` | A planning run observes real things by executing the pipeline, but `impl-guide` emits only a `guide`, which cannot open cases, so those observations have no route onto the graph at all. `start-impl` has `implementation_report` and `impl-verify` has `verification_report`; `impl-guide` has nothing, and this table exists only because it can be handed to another skill by hand. | Either give the planning run an observing artifact type distinct from the plan, or state in the skill that its process findings must be reproduced verbatim by the next observing run, naming which one and in what structure. |
| GUIDE-3 | Process defect | medium | `start-impl/SKILL.md`; `impl-verify/SKILL.md`; `references/lineage-v4.md` | "Carry the findings into that run's output" is satisfiable by prose, while `ingest-findings` can only read a findings table with the four normalized columns. The v3 verification carried `PROC-1…15` in its `Next step` paragraph and not in its findings table; by the time anyone noticed, the ref gate had closed the window permanently. | State that carrying a finding forward means reproducing it as a row in the receiving artifact's findings table, and pin the column set in the contract beside the producer-key scheme. |
| GUIDE-4 | Process defect | medium | `impl-guide/SKILL.md` step 6.2 | The guide filename rule `{report-name-without-extension}-impl-guide-{artifact_id}.md` composes badly on a chained source: planning off a verification report of a guide produced a 130-character name containing "impl-guide" twice and two full artifact IDs. | Name the guide from its artifact ID plus a short slug. The ID is the authority and the source is already stated in the Lineage block. |
| GUIDE-5 | Contract gap | medium | `impl-guide/SKILL.md` NEXT STEP | The skill instructs the operator to invoke `/start-impl` with "this exact guide artifact ID, its content digest" — a value the guide cannot contain, since it is the digest of its own bytes. It exists only in the `artifact_registered` event, and nothing tells anyone to read it from there. | Say the digest comes from the registration event, and have the skill print it after registering. |
| GUIDE-6 | Process defect | medium | `start-impl/SKILL.md`; `references/lineage-v4.md` | `PROC-8` confirmed by recurrence rather than restated: with no defined digest input, this planning run invented a second convention (canonical JSON over `{case_id, hypothesis}`) different from the previous session's (finalized document bytes). Two sessions, two conventions, so the digests the anti-loop guard compares are not comparable across them. | Unchanged from `PROC-8`: define the digest input in the contract, ideally as a named artifact type so it is verifiable rather than asserted. |
| GUIDE-7 | Process defect | low | `impl-guide/SKILL.md` step 6 | The skill finalizes and registers the guide with no step that collects what the planning run itself discovered, so a defect found at step 1 can reach the operator only in chat — and the artifact is immutable the moment it is bound. This is `PROC-15`'s defect in a second skill, and it forced this superseding revision. | Add a collect-process-findings step before finalization, as `PROC-15` asks for `start-impl`. |
| GUIDE-8 | Naming inconsistency | low | `lineage/cli.py` | The CAS precondition flag is `--expect` on `append`, `register-artifact` and `record-integration`, while every contract sentence, request field and error string calls it `expected_graph_heads`. Cost one failed invocation this run. | Accept `--expected-heads` as an alias, or rename and retain the old spelling. |

**Mechanisms this run validated — do not "fix" these.** `ingest-findings` is
idempotent and its `(artifact_id, producer_key)` identity is right — the same
report can gain rows later without duplicating cases. The refusal to plan
`PROC-1…4` as spot edits was correct: they are contradictions *between* skills.
And the ordering warning in the invocation was load-bearing — planning before any
movement record is what kept this report's window open at all.

## Notes for `/start-impl`

- **Record the movement first.** The tree is ahead of the graph's registered head
  (`7ae66e02…`); a snapshot at planning time read
  `sha256:7f2844baa7d1aecf780e9b20c2399c8ac3600f1017694a8ef9901a596034c97f`.
  `attempt_started` requires `expected_head_set == current_refs`, so the
  out-of-pipeline movement record belongs at the start of `/start-impl` — it was
  deliberately **not** made during planning, because advancing `current_refs`
  past `7ae66e02…` would have permanently closed this report's planning window
  (`_resolve_guide` gates `source_ref_set` through `_current_ref_gate`).
  Re-snapshot before recording: if the fresh digest equals the resolver's
  `actual_ref_set`, nothing moved and no movement event should be written.
- **Four attempts, one per card.** See *The digest convention this guide uses*.
- **Do not run `lint` inside agent worktrees** (`PROC-12`) — the ledger there is
  absent or a stale copy. It is an orchestrator check.
- **Quality tier is 1 only.** This repository has no coverage, mutation, lint or
  package tooling. Per `references/quality-feedback-loop.md` the correct action
  is to skip, not to introduce one. Baseline: `python3 -m unittest discover -s
  tests -t .` → 164 tests, OK.
- **State the expected base commit in every agent prompt** and verify it before
  each cherry-pick (`PROC-7`).
- **Mandatory, and the reason this revision exists: carry `GUIDE-1…8` into your
  own findings table and admit them.** Your implementation report is an
  `implementation_report`, which *can* open cases, and it will be registered at
  the head your run produced — current at that moment. Reproduce the eight rows
  above verbatim in its findings table (same four normalized columns), add
  whichever `PROC-` rows you confirm are still true at that head, and run
  `ingest-findings` against your own report **immediately after registering it**,
  before anything else moves the head. That is the only frontier where the window
  is open (`GUIDE-1`), and paraphrasing a row opens a duplicate case rather than
  the intended one (`GUIDE-3`).

## Suggested Memory Updates

### Feedback

- **A refusal is evidence, but "the gate refused" is not yet "the gate was
  right".** `ingest-findings` refused `PROC-1…15` with `STALE_CODE_HEAD`, and r1
  of this guide defended the refusal on merit — arguing the rows would open a case
  for a defect already fixed. That defence was wrong: the contract states plainly
  that a case may open for a defect the report itself calls fixed, because `open`
  means *no attempt has been recorded as receiving this*. The mechanics were real
  and the justification was invented around them. **Why:** a refusal that is
  merely mechanical reads exactly like a principled one, and rationalising it
  converts a bug into a rule nobody will question again. **How to apply:** when a
  gate refuses, state the mechanism first, then look for the contract sentence
  that either backs it or contradicts it — and if the ledger already holds the
  fact the gate failed to read, that is a defect, not a policy.

- **Two functions written in the same session can disagree about reading the same
  evidence.** `heads_carried_into` was added this session so `/impl-verify` could
  walk the recorded head chain; `ingest-findings`, also touched this session,
  still compares ref sets for equality and refuses. **Why:** the fix for one
  instance of a failure shape does not propagate to its siblings on its own.
  **How to apply:** when a rule is relaxed to read recorded evidence, grep for
  every other site comparing the same thing for equality before calling it done.

## NEXT STEP

`/start-impl` in a **new session**, with:

- guide artifact `artifact_v3_verify_plan_20260727_r2` — **this revision**, not
  the superseded `artifact_v3_verify_plan_20260727` — and run
  `run_v3_verify_planning_20260727`. Its content digest is not printed here: a
  document cannot contain its own digest. Read it from the `artifact_registered`
  event this revision's registration produced, never from a filename (`GUIDE-5`).
- cases `case_90ded47282637a0fc9000cb4`, `case_8b8803ac6f63ef2cfee25bde`, `case_8649476f85e85e6bd722eb35` (Round 1); `case_fc74fd0276d61a22b0baf5e2` (Round 2)
- expected graph head: the frontier this revision's registration leaves
- expected code head: the movement record's result ref set, taken at the start of that run

Its implementation report must carry `GUIDE-1…8` as findings-table rows and admit
them through `ingest-findings` immediately after registering itself — see
*Notes for `/start-impl`*. That, not a re-review, is what puts `GUIDE-1` (and
through it `PROC-1…15`) back in the pipeline.

Then `/impl-verify` on this guide, then `/impl-guide` on the resulting cases —
`GUIDE-1` first. `/redo-code-review` against `artifact_code_review_20260727_v3`
afterwards, for the coverage the pipeline itself never observed.
