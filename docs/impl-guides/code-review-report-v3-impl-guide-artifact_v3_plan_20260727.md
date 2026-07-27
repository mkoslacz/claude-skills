# Implementation Guide — code-review-report-v3

- **Source:** `docs/audits/code-review-report-v3.md`
- **Generated:** 2026-07-27
- **Severity filter:** low (all 13 findings become cards)
- **Toolkit version:** 1.14.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative N/A
- **Planning run / guide artifact:** `run_v3_planning_20260727` / `artifact_v3_plan_20260727`
- **Based on:** source artifact `artifact_code_review_20260727_v3` at digest `sha256:df3353a9d2c5f440c252e36ac1b1fee3d67198f0a3b937cfc64566c1c52f725c`, producing run `run_code_review_20260727_v3`, ref set `repo_claude_skills`/`toolkit` @ `sha256:535dcf5439cd31e5438b92dbccd43fa47ce8004c9ba9f9d7fc5a800ab0f106ba`; graph frontier `evt_40de6420c77a552e7a1643cc`
- **Cases:** all 13 open cases — each card below names exactly one.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Hardens the review lineage graph's admission boundaries — narrowing the generic event writer, binding ingress to its validated frontier and locator, unioning snapshot exclusions — and adds the one read-only projection command that four blocked report columns depend on, planned from the v3 delta audit which found zero of nine prior findings fixed.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/audits/code-review-report-v3.md` at worktree/uncommitted (the repository has uncommitted changes on `main`)
- **Retrieval terms:** review lineage graph admission boundary, dedicated event writer, ingress CAS frontier, snapshot exclusion union, read-only case projection, artifact finalization order, attemptless movement record

## Read this before planning your round

**Nine of these thirteen cases have been open across two audits with zero
attempts ever recorded.** This guide is the first plan against them that stands
on real graph identity. That is the reason the guide exists; it is also the
reason not to be clever. Each card is scoped so it can actually finish.

Three constraints that are not negotiable:

- **`lineage/` is now in scope** — unlike the previous guide, which was
  markdown-only. But `tests/` is in scope too, and each workstream owns exactly
  one test file. Do not write into another workstream's test file.
- **`references/lineage-v4.md` documents behaviour; it does not define it.**
  Where a card changes code that the reference describes, update the reference
  in the same card. Where they disagree after your change, the code is wrong
  until the reference says otherwise.
- **No card may close a case.** Only `/impl-verify` does that, and only after a
  real attempt. Implementing a card is not evidence that its finding is gone.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Dedicated writer per provenance-establishing event | IMPL-6 | `lineage/model.py`, `lineage/cli.py` | IMPL-6, and every future event type |
| Read-only case projection | IMPL-11 | `lineage/projection.py` (new), one CLI subcommand | IMPL-11; unblocks impl-verify, redo-code-review, ux-review, conversion-review columns |
| Contract tests aimed at the routing preflight | IMPL-12 | `tests/test_lineage_v4_routing_contract.py` (new) | IMPL-12, IMPL-13 |

**Cards that CREATE patterns run before cards that USE them.** IMPL-6 precedes
IMPL-11 because the projection command must route through the CLI surface IMPL-6
reshapes.

---

## Workstream A — ingress admission (`lineage/ingress.py`)

Owns `lineage/ingress.py` and `tests/test_lineage_v4_review_ingress.py`
exclusively. Five cards, sequential within the workstream; IMPL-1 and IMPL-2
touch the same function and must be done together in that order.

### IMPL-1: Carry the preflight-validated frontier into the CAS append

**Source:** code-review-report-v3#2
**Case ID:** `case_c68a0318943ba1f644159199`
**Hypothesis ID:** `hyp_2a428dce67118b97` — `sha256:8d4261da66822e6d17b09d97b4eb4ac65a0d1930e06e3256c84f3eb6becb5536`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** critical
**Workstream:** A — ingress admission
**Model:** opus

#### Context

`ingest_review` calls `root_review_preflight`, which validates the caller's
`expected_graph_heads` against the graph. It then throws that validation away:
`lineage/ingress.py:304` re-reads `graph_heads(root)` and everything downstream
appends against whatever is current *now*. An event landing between the two
reads is silently accepted instead of returning `stale`.

The same shape exists on the merge path (`:629-662` in the v2 report's
numbering — locate it by the identical re-read, not by line number).

This is the graph's own CAS guarantee not being honoured by its most important
writer. `_append_event` does compare expected against actual (`model.py:2094-2101`);
ingress just never hands it the frontier the caller asserted.

#### What to do

1. Thread the frontier the preflight validated through to the append, instead of
   re-reading heads. The value the caller asserted is the only one that may
   authorize the write.
2. Make root initialization plus review ingest a single locked/transactional
   admission path, so the `GENESIS` branch cannot interleave either.
3. Do the same on the merge ingress path.

Follow the pattern in `_append_event` — it already takes `expected_heads` and
raises `StaleGraphHead`. The fix is to stop discarding what preflight proved.

#### Scope
- Files: `lineage/ingress.py`
- Tests: `tests/test_lineage_v4_review_ingress.py`
- New files: none

#### Definition of Done
- [ ] No path between preflight and append re-derives heads from disk
- [ ] An event appended between preflight and ingest produces `stale`, not a successful write
- [ ] The merge ingress path has the same property
- [ ] A deterministic race test exists and fails against the old code
- [ ] `python3 -m unittest discover -s tests -t .` passes
- [ ] `python3 references/lineage-v4.py lint --root .` returns `complete`

#### Edge cases
- The legitimate `GENESIS` case: the caller asserts `GENESIS`, initialization happens, and the ingest appends. That must still work in one transaction.
- A caller that omits `expected_graph_heads` entirely — that is IMPL-3's problem; do not fix it here, but do not make it worse.

#### Test scenarios
- **Integration:** preflight → inject a competing valid event → ingest must return `stale` and append nothing.
- **Integration:** the same on the merge path.
- **Regression:** the normal happy path still ingests on a clean frontier.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2 (same function)

---

### IMPL-2: Validate every case operation before any write

**Source:** code-review-report-v3#3
**Case ID:** `case_90ded47282637a0fc9000cb4`
**Hypothesis ID:** `hyp_415068e08e3853ba` — `sha256:e4e310bd769f25543287a9532f9388cadb3331088bc7143cb2cb0cd7fdf5174c`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** critical
**Workstream:** A — ingress admission
**Model:** opus

#### Context

At `lineage/ingress.py:304-321`, `init_ledger()` runs *before*
`_prepare_case_operations()` — which is where a malformed finding list raises.
The command then returns `appended: false` while `project_registered` and
`repository_registered` remain on disk.

The result is a graph that exists but has no review in it, in a state no legal
sequence produces. Worse, the next root review against that repo now finds a
non-`GENESIS` graph and fails with `ROOT_REVIEW_EXPECTS_EXISTING_GRAPH` — the
exact trap `references/lineage-v4.md` > `### Never prepare the graph for a
review` warns operators about, reached here by the tooling itself.

#### What to do

1. Prepare and validate the complete case-operation set before any write occurs.
2. Or, if that is not cleanly separable, journal the init and the review receipt
   as one atomic batch the way `init` already journals its two-event bootstrap.
3. Whichever route, a rejected ingress must leave `GENESIS` exactly as it found it.

#### Scope
- Files: `lineage/ingress.py`
- Tests: `tests/test_lineage_v4_review_ingress.py`
- New files: none

#### Definition of Done
- [ ] A malformed finding list against an empty graph leaves `graph_heads` at `GENESIS`
- [ ] Malformed mappings, duplicate producer keys, and invalid related-case references are all covered
- [ ] `appended: false` is never returned with events on disk
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases
- A finding list that is valid but empty — decide and state whether that is legal; do not leave it to inference.
- Failure *after* a legitimate init on an already-non-empty graph: nothing to roll back, but the error must still be structured.

#### Test scenarios
- **Integration:** each malformed-input class against `GENESIS` → no event files exist afterwards.
- **Regression:** a valid first ingest still initializes and ingests atomically.

#### Dependencies
- Blocked by: IMPL-1 (same function — sequence within the workstream)
- Blocks: nothing

---

### IMPL-3: Require an explicit graph frontier at every entry point

**Source:** code-review-report-v3#4
**Case ID:** `case_cbc040022b42b4ea238c4a39`
**Hypothesis ID:** `hyp_a8bc1dc8c43ba0d7` — `sha256:f5fb167ca41a4ec535682c2088bb7a16247cfac689c2e31b2dc06b73797d74b4`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** medium
**Workstream:** A — ingress admission
**Model:** sonnet

#### Context

`lineage/ingress.py:262` declares `expected_graph_heads: ... = GENESIS`, and
`lineage/cli.py:242` supplies `request.get("expected_graph_heads", "GENESIS")`.
So omitting the field is read as asserting an empty graph.

The preflight two hundred lines away already requires it explicitly
(`:179-183`, `MISSING_REF:expected_graph_heads`). One entry point demands the
assertion; the other invents it. The contract's whole position is that a
frontier is something the caller states, never something the tool assumes.

#### What to do

1. Remove the `GENESIS` default from the public `ingest_review` signature.
2. Remove the CLI's `"GENESIS"` fallback; a missing field is a structured
   `MISSING_REF:expected_graph_heads`, not a guess.
3. Check the merge path for the same defaulting and fix it there too.

#### Scope
- Files: `lineage/ingress.py` (and note the CLI line for Workstream B — do **not** edit `lineage/cli.py` yourself)
- Tests: `tests/test_lineage_v4_review_ingress.py`
- New files: none

#### Definition of Done
- [ ] No entry point substitutes a frontier the caller did not supply
- [ ] An omitted `expected_graph_heads` returns `MISSING_REF:expected_graph_heads` and writes nothing
- [ ] A genuine first review still works by asserting `GENESIS` explicitly
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases
- Existing callers inside `lineage/` that relied on the default — find them with grep before removing it, and make each one explicit.

#### Test scenarios
- **Unit:** `ingest_review` without the field → structured unavailable, no write.
- **Regression:** explicit `GENESIS` on an empty graph still initializes.

#### Dependencies
- Blocked by: none
- Blocks: nothing (the CLI half is IMPL-8's file — coordinate at integration)

---

### IMPL-4: Bind the document locator to the admitted snapshot ref

**Source:** code-review-report-v3#5
**Case ID:** `case_fc74fd0276d61a22b0baf5e2`
**Hypothesis ID:** `hyp_11646e7e1b14662d` — `sha256:d8f2028e6e9851e1873d97f00b9ed8f241d42419c26a0cb7b3027973a1d34485`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** medium
**Workstream:** A — ingress admission
**Model:** opus

#### Context

`document_ref` passes through `validate_document_ref` (`lineage/ingress.py:178`,
`:515`), which checks *syntax* — the `repo:…@…:path` shape, no `artifact://`, no
traversal. Nothing compares the revision embedded in the locator to the ref set
actually being admitted, and nothing binds the locator's repo key to the
registered repository.

So an artifact can be recorded as living at a revision it does not live at. This
was demonstrated during the v3 audit: the movement receipt's `document_ref`
names `@sha256:535dcf…` and no check ever compared it to anything.

#### What to do

1. Introduce one canonical repository/locator parser and use it everywhere a
   `document_ref` is validated.
2. Reject absolute repo keys.
3. Require the locator's repo key to equal the registered `repo_key`, and its
   revision to equal the admitted source ref's head/content digest.

#### Scope
- Files: `lineage/ingress.py`; the parser may live in `lineage/model.py` **only if** it already hosts `validate_document_ref` — check before writing, and if it does, coordinate with Workstream B rather than editing that file
- Tests: `tests/test_lineage_v4_review_ingress.py`
- New files: `lineage/locator.py` if a shared home is needed

#### Definition of Done
- [ ] One parser, used by every `document_ref` validation site
- [ ] A locator whose revision differs from the admitted ref is rejected with a named error
- [ ] A locator whose repo key differs from the registered repository is rejected
- [ ] `references/lineage-v4.md`'s locator paragraph matches the new behaviour
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases
- A monorepo component whose ref set has several entries — state which one the locator must match, or require the locator to name the component.
- Existing registered artifacts whose locators would now fail: this is validation at write time only. Do not retro-validate the ledger; say so in the reference.

#### Test scenarios
- **Unit:** matching locator accepted; mismatched revision rejected; mismatched repo key rejected; absolute key rejected.
- **Regression:** every existing fixture still ingests.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: Verify raw source bytes immediately before merge

**Source:** code-review-report-v3#6
**Case ID:** `case_2190d1fac61ab01e3754eb7e`
**Hypothesis ID:** `hyp_4b9223d160d90d46` — `sha256:dd83b7b0cba69c06c06c895098b8ba5862393e08b9f65e32978f34ea3b7dc996`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** medium
**Workstream:** A — ingress admission
**Model:** opus

#### Context

Merge ingress checks that each declared `artifact_digest` equals the digest the
graph already recorded (`lineage/ingress.py:404-406`). It never re-reads the
local source report files. A source report edited after registration merges
under its old digest, and the merged artifact then carries rows sourced from
bytes nobody checked.

`register-artifact` and `verify-artifact` already establish the pattern: the
raw bytes are the proof, and a recorded digest is only a claim about them.

#### What to do

1. Require the merge request to supply a file path (or proof map) per source artifact.
2. Verify each source artifact's raw bytes immediately before the merge ingest, using the same digest routine `verify-artifact` uses.
3. A mismatch appends nothing and returns a named error.
4. Update `merge-reviews/SKILL.md` to pass the new input — that file is **Workstream D's**, so record the required change in your report and do not edit it.

#### Scope
- Files: `lineage/ingress.py`
- Tests: `tests/test_lineage_v4_review_ingress.py`
- New files: none

#### Definition of Done
- [ ] Merge requires and verifies raw source bytes for every source artifact
- [ ] A tampered source report blocks the merge with a named error and no append
- [ ] E2E coverage: register → tamper → merge blocked
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases
- A source artifact whose file is legitimately absent (registered in another checkout) — decide whether that is `unavailable` or an explicit opt-out, and state it. Do not silently skip verification.

#### Test scenarios
- **Integration:** merge with intact sources succeeds; merge with one byte changed is blocked.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream B — writer authority and CLI surface (`lineage/model.py`, `lineage/cli.py`)

Owns `lineage/model.py`, `lineage/cli.py` and
`tests/test_lineage_v4_hardening.py` exclusively.

### IMPL-6: Narrow the generic writer to ordinary lifecycle events

**Source:** code-review-report-v3#1
**Case ID:** `case_fcbca89741168f5c346e6e68`
**Hypothesis ID:** `hyp_0f9b78eb8c63af59` — `sha256:9da0f626d316b06cfadf897f073bb7790001e739e36339b4a6c30f1e37558610`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** critical
**Workstream:** B — writer authority
**Model:** opus

#### Context

`append_event` (`lineage/model.py:2123-2124`) rejects exactly one event type,
`verification_recorded`. Everything else that establishes provenance —
`project_registered`, `repository_registered`, `review_ingested`,
`review_merged`, `artifact_registered`, `integration_recorded` — can be
hand-written through the public `append` CLI with no external proof at all.

This is not theoretical. The v3 audit's own movement record was written this
way: a `run_recorded` and an `integration_recorded` straight through the generic
writer. The dedicated adapters exist and are bypassable.

`impl-verify-record` is the shape to copy — one narrow command, stamping its
producer, verifying its evidence immediately before the CAS append.

#### What to do

1. Decide the allowlist: which event types are *ordinary lifecycle records* the
   generic writer may still emit, and which are provenance-establishing and need
   a dedicated writer. State the criterion in `references/lineage-v4.md`, do not
   just encode it.
2. Give each provenance-establishing type a dedicated writer that verifies its
   external evidence immediately before appending, and route the CLI to it.
3. Make `init` internal/recovery-only at the API level, matching what the
   reference already says about it.
4. Add a rejection test per event type — the generic writer must refuse each one
   by name.

#### Scope
- Files: `lineage/model.py`, `lineage/cli.py`
- Tests: `tests/test_lineage_v4_hardening.py`
- New files: none

#### Definition of Done
- [ ] The generic `append` refuses every provenance-establishing event type, each with a named error
- [ ] Every such type has a dedicated writer that verifies its evidence before the append
- [ ] `init` is not reachable as a normal public operation
- [ ] One rejection test per refused event type
- [ ] `references/lineage-v4.md` states the criterion that decides which is which
- [ ] The out-of-pipeline movement route still works — it currently uses generic `append` and will need the new writer
- [ ] `python3 -m unittest discover -s tests -t .` passes; `lint` returns `complete`

#### Edge cases
- **The movement route breaks if you forget it.** `### Out-of-pipeline code movement` instructs `append` for `run_recorded` and `integration_recorded`. Update that procedure in the same card, or you will document a route that no longer runs.
- Recovery paths (`recover-init`, `recover-legacy-bootstrap`) must keep working.
- The authority boundary is a workflow guarantee, not a security one against arbitrary file writes — keep the existing docstring's honesty about that.

#### Test scenarios
- **Unit:** generic `append` refuses each provenance event by name.
- **Integration:** each dedicated writer succeeds with valid evidence and refuses without it.
- **E2E:** a full root review → guide → movement sequence still completes.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-11 (reshapes the CLI surface it adds to)

---

### IMPL-7: Allow an empty `case_ids` for an attemptless movement record

**Source:** code-review-report-v3#12
**Case ID:** `case_dd63e4b49cd1fd1df53548cf`
**Hypothesis ID:** `hyp_b55ec25a236f1d0f` — `sha256:d8b12e3e94efd9d1c12d291445e01455dbe11a61bee7b5bb8a4a36898b0837fe`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** low
**Workstream:** B — writer authority
**Model:** sonnet

#### Context

`lineage/model.py:1197-1198` requires `integration.case_ids` to be non-empty.
For a merge or cherry-pick carrying real attempts that is right. For the
attemptless `manual_hotfix` that records out-of-pipeline code movement it forces
the event to name cases the movement did not repair — while
`references/lineage-v4.md` > `## CAS, worktrees, and manual changes` warns that
"the target ref cannot be silently attributed to an unrelated fix".

The two rules contradict each other, and the v3 movement record had to work
around it in prose.

#### What to do

1. Permit an empty `case_ids` **only** when `attempt_ids` is empty — a movement
   record that claims no repair may name no case.
2. Keep the requirement everywhere an attempt is attached.
3. Update `### Out-of-pipeline code movement` to drop the workaround paragraph
   and its Known Issues cross-reference.

#### Scope
- Files: `lineage/model.py`, `references/lineage-v4.md`
- Tests: `tests/test_lineage_v4_hardening.py`
- New files: none

#### Definition of Done
- [ ] Empty `case_ids` accepted iff `attempt_ids` is empty; still rejected otherwise
- [ ] The movement procedure no longer instructs naming an unrepaired case
- [ ] `python3 -m unittest discover -s tests -t .` passes; `lint` on the existing ledger still `complete`

#### Edge cases
- The already-recorded `evt_movement_20260727_integration` names a case under the old rule. It is immutable and stays. Do not retro-validate it, and say so.

#### Test scenarios
- **Unit:** attemptless integration with empty `case_ids` accepted; with attempts and empty `case_ids` rejected.

#### Dependencies
- Blocked by: none (shares `lineage/model.py` with IMPL-6 — sequence within the workstream)
- Blocks: nothing

---

### IMPL-8: Atomic, structured snapshot manifest write

**Source:** code-review-report-v3#13
**Case ID:** `case_e137031a220fc3c7afc7d366`
**Hypothesis ID:** `hyp_1a39c93f1bfba189` — `sha256:ae43391272217540abbc950937583de33ea63b5885b370ee0a79a6a6eda85780`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** low
**Workstream:** B — writer authority
**Model:** sonnet

#### Context

`lineage/cli.py:205` writes the snapshot manifest with a direct `write_text`.
An invalid output target raises an unstructured traceback instead of the
deterministic status this CLI returns everywhere else, and an interrupted write
leaves a partial manifest that later verifies as corrupt rather than absent.

#### What to do

1. Write a temporary manifest beside the target and atomically replace it.
2. Convert `OSError` into the CLI's structured unavailable/invalid response with the standard exit code.
3. While in this file, apply IMPL-3's CLI half: remove the
   `request.get("expected_graph_heads", "GENESIS")` fallback at `:242`.

#### Scope
- Files: `lineage/cli.py`
- Tests: `tests/test_lineage_v4_hardening.py`
- New files: none

#### Definition of Done
- [ ] Manifest write is atomic (temp + replace)
- [ ] An unwritable target returns a structured result and the documented exit code, never a traceback
- [ ] The CLI no longer defaults `expected_graph_heads`
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Test scenarios
- **Unit:** unwritable output path → structured result, correct exit code.
- **Unit:** omitted `expected_graph_heads` → `MISSING_REF`, no write.

#### Dependencies
- Blocked by: none (shares `lineage/cli.py` with IMPL-6 — sequence within the workstream)
- Blocks: nothing

---

## Workstream C — snapshot exclusions (`lineage/snapshot.py`)

### IMPL-9: Union caller exclusions with the immutable defaults

**Source:** code-review-report-v3#7
**Case ID:** `case_8649476f85e85e6bd722eb35`
**Hypothesis ID:** `hyp_57805fb23268e36f` — `sha256:0c5f160761651d225a61fdab9528421d7da5b7ba265047181ae4ad9d095a8298`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** medium
**Workstream:** C — snapshot exclusions
**Model:** sonnet

#### Context

`lineage/snapshot.py:56`:

```python
values = DEFAULT_EXCLUSIONS if exclusions is None else tuple(exclusions)
```

Caller exclusions **replace** the mandatory `.git` and `.review-lineage`
defaults rather than extending them. Every documented review flow passes
`--exclude docs/audits`, so every one of them silently drops the protective
defaults and can include its own event log in the snapshot it is about to admit.

Demonstrated during the v3 audit: both defaults had to be restated by hand.

#### What to do

1. Always union validated caller exclusions with `DEFAULT_EXCLUSIONS`.
2. Add generated Python bytecode (`__pycache__`) to the defaults.
3. Update every command example in `references/lineage-v4.md` and the review
   skills that currently restate `.git` / `.review-lineage` — **name them in
   your report**, do not edit skills owned by Workstream D.

#### Scope
- Files: `lineage/snapshot.py`
- Tests: `tests/test_lineage_v4_validation.py`
- New files: none

#### Definition of Done
- [ ] `.git` and `.review-lineage` are excluded regardless of what the caller passes
- [ ] `__pycache__` is excluded by default
- [ ] The manifest still records the effective exclusion list
- [ ] A CLI E2E creates report output and the snapshot still verifies
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases
- A caller who genuinely wants `.review-lineage` snapshotted has no route now, and should not get one — state that in the docstring.
- Existing manifests recorded the old effective list; they remain valid. Do not migrate them.

#### Test scenarios
- **Unit:** `--exclude docs/audits` alone still excludes `.git` and `.review-lineage`.
- **E2E:** snapshot → write a report into an excluded dir → `verify-snapshot` still `complete`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream D — skill instruction order (`impl-guide`, `start-impl`, `impl-verify` SKILL.md)

### IMPL-10: State one executable artifact finalization order

**Source:** code-review-report-v3#8
**Case ID:** `case_800bf52e2ea77617c8e0ac57`
**Hypothesis ID:** `hyp_a4d63dbfca692481` — `sha256:febdc242c24a9d14b0baf5bd1de0d003c6b5b9d7291c92fe65b01e2af928ff05`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** medium
**Workstream:** D — skill instruction order
**Model:** opus

#### Context

The three pipeline skills prescribe three different, mutually inconsistent
orders, and one of them cannot run at all:

- `impl-guide/SKILL.md:162-166` — "Finalize the guide bytes, bind their raw digest through `register-artifact`, and append a `run_recorded` planning event plus an `artifact_registered` guide event". This registers the artifact **before** the run it resolves. `_apply_artifact` looks up `run_id` and would fail. It also implies the artifact event is appended twice.
- `start-impl/SKILL.md:521-525` — requires the report artifact's digest "before writing any summary", i.e. before the bytes it hashes exist.
- `impl-verify/SKILL.md:186-189` — orders run before artifact correctly, but never binds raw bytes through `register-artifact`.

**The order that actually executes, confirmed by running it during the v3 audit,
is: `run_recorded` → `register-artifact` (finalized bytes) → dependent event.**
That sequence produced `run_movement_20260727` → `artifact_movement_receipt_20260727`
→ `evt_movement_20260727_integration` without error.

#### What to do

1. Write that one order once, in `references/lineage-v4.md`, as an executable
   sequence: preflight → finalize bytes → record run → register exact bytes on
   the next frontier → dependent events → lint/resolver postflight.
2. Replace all three skills' local wording with the same phrasing, pointing at
   the reference rather than restating the rationale.
3. Add raw-byte binding to `impl-verify`'s verification artifact — it is the one
   artifact type that never gets it.

#### Scope
- Files: `references/lineage-v4.md`, `impl-guide/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`
- Tests: `tests/test_lineage_v4_code_product_contract.py`
- New files: none

#### Definition of Done
- [ ] The order appears once in `references/lineage-v4.md` and is quoted, not paraphrased, by all three skills
- [ ] No skill instructs registering an artifact before its run exists
- [ ] No skill instructs hashing bytes before they are written
- [ ] `impl-verify` binds its verification artifact's raw bytes
- [ ] A contract test pins the order sentence in all three skills
- [ ] `./install.sh` runs clean; `python3 -m unittest discover -s tests -t .` passes

#### Edge cases
- `ingest-review` is atomic and does run + artifact + observations in one call — the order does not apply to it. Say so explicitly, or the next reader will "fix" the ingress to match.
- If IMPL-6 lands first and changes which writer registers artifacts, quote the new command names.

#### Test scenarios
- **Contract:** the exact order sentence is present in all three skills.
- **Manual trace:** follow `impl-guide`'s instruction literally against a scratch ledger — it must complete.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream E — case projection (`lineage/projection.py`, one CLI subcommand)

### IMPL-11: Add the read-only case projection command

**Source:** code-review-report-v3#9
**Case ID:** `case_373ae0f84de280040b83386e`
**Hypothesis ID:** `hyp_d6162767f5cc11e5` — `sha256:9c64ed2af149e406a362502a369463196f643e24b34ddc77d0730a8b7a704c1f`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** medium
**Workstream:** E — case projection
**Model:** opus

#### Context

**This one card unblocks four documented dead ends.** The graph records all
three values; nothing projects any of them back out:

- **Attempts per case.** `cases[case_id]["attempts"]` exists (`lineage/model.py:1054`). `impl-verify/SKILL.md:429-431` instructs reading it "from the graph projection", but `lint` returns aggregate counts and `resolve` returns `case_ids` — nothing returns it. The `Attempts` column and its 3-attempt scoping escalation are unfillable.
- **Earliest observation per case.** IMPL-18 of the previous guide was dropped entirely for exactly this reason; the delta reports in `redo-code-review`, `ux-review` and `conversion-review` still have no first-observed column.
- **Last ingress `match` verdict.** `case_mapping` is returned by `ingest-review` *after* the artifact is hashed, so it can never reach a saved report — only the chat display.

Filling any of these from a previous report is the banned carry-forward. The
missing thing is one read-only command.

#### What to do

1. Add a read-only projection module and one CLI subcommand — suggested
   `project-cases` — returning, per case: `case_id`, current outcome, attempt
   count, the attempt list with `hypothesis_id` / `hypothesis_digest` /
   `root_cause_digest` / `evidence_state`, the earliest observation
   (artifact/run/ref), and the most recent ingress `match` verdict.
2. Read-only and side-effect free: it appends nothing and takes no writer lock.
3. Wire the four consumers to it — but the SKILL.md edits belong to the skills
   themselves; make them, since no other workstream in this round owns
   `redo-code-review`, `ux-review`, `conversion-review` or `impl-verify`
   **except** Workstream D, which owns `impl-verify/SKILL.md`. Coordinate that
   one file at integration; do the other three here.

#### Scope
- Files: `lineage/cli.py` (one subcommand), `redo-code-review/SKILL.md`, `ux-review/SKILL.md`, `conversion-review/SKILL.md`, `references/lineage-v4.md`
- Tests: `tests/test_lineage_v4_projection.py` (new)
- New files: `lineage/projection.py`

#### Definition of Done
- [ ] `project-cases` returns per-case attempts, earliest observation and last `match`, and appends nothing
- [ ] Every field it returns exists in `lineage/model.py` — verify each
- [ ] `impl-verify`'s `Attempts` column names this command as its source (coordinate the file with Workstream D)
- [ ] The three delta reports gain the first-observed column with this command as its stated source
- [ ] No skill instructs copying a version forward from a previous report, and no "fixed in" cell is introduced
- [ ] `python3 -m unittest discover -s tests -t .` passes; `lint` unaffected

#### Edge cases
- A case with no attempts → count 0 and an empty list, never a missing key.
- A case observed for the first time in the current run → its own run's identifier, not a blank.
- A case whose last ingress was non-`complete` → the verdict is absent, and the consumer must render an empty cell with a reason rather than defaulting to `new`.

#### Test scenarios
- **Unit:** a case with three attempts across two guides reports 3 with distinct hypothesis digests.
- **Unit:** a case observed in v1 and v3 reports v1 as earliest.
- **Integration:** the command takes no lock and leaves the event count unchanged.

#### Dependencies
- Blocked by: IMPL-6 (reshapes the CLI surface this adds to)
- Blocks: nothing

---

## Workstream F — contract tests (`tests/test_lineage_v4_routing_contract.py`)

### IMPL-12: Pin the routing preflight and movement contract

**Source:** code-review-report-v3#10
**Case ID:** `case_0ffc4d4065ef030abdf3e65b`
**Hypothesis ID:** `hyp_3acb64b78d6a35ba` — `sha256:aa4c36dcd87223c54ed234e9d26efe487547490bb9c16b13251e8fd62d4eac5c`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** medium
**Workstream:** F — contract tests
**Model:** opus

#### Context

`grep -rln 'Routing preflight\|Out-of-pipeline\|STALE_CODE_HEAD' tests/` returns
nothing. The routing preflight is ~130 lines of contract wired by name into nine
skills and is 1.14.0's headline change; the movement route is the only path back
onto the graph after out-of-pipeline work. Neither is tested.

Meanwhile much smaller statements — the ingress headings, merge phrasing — are
pinned by exact-string assertions. Coverage here is allocated by when the tests
were written, not by what carries weight.

#### What to do

1. Pin the routing table's detected states and their actions.
2. Pin `### Out-of-pipeline code movement` by name and its distinguishing test
   (one head → movement; several heads → reconciliation; any other stale → BLOCKED).
3. Assert every one of the nine graph-touching skills invokes `## Routing
   preflight` by name and carries the `STALE_CODE_HEAD` carve-out line.
4. Assert no skill restates the procedure rather than pointing at it.

#### Scope
- Files: none outside tests
- Tests: `tests/test_lineage_v4_routing_contract.py` (new)
- New files: that test file

#### Definition of Done
- [ ] The nine skills are asserted by name, not by a glob that silently passes when a skill is renamed
- [ ] The routing table states and the movement section name are pinned
- [ ] Each carve-out line is asserted per skill
- [ ] The test fails if a skill drops its invocation
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases
- IMPL-10 rewrites finalization wording in three of those skills — assert the routing lines, not neighbouring text, so the two cards do not fight.
- Keep assertions to sentences that carry meaning; pinning whole paragraphs makes every edit a test failure.

#### Test scenarios
- **Contract:** delete a carve-out line in a scratch copy → the test fails naming the skill.

#### Dependencies
- Blocked by: IMPL-10 (it edits three of the asserted skills)
- Blocks: nothing

---

### IMPL-13: Cover the attemptless integration path end to end

**Source:** code-review-report-v3#11
**Case ID:** `case_2646a34f54ab730a65e91c82`
**Hypothesis ID:** `hyp_e4f33d0342a150a0` — `sha256:b1c7e5ff3b7882bf0480c1cbe05df57eeaf3fb74c61fec5ac5bde47851f9eecd`
**Source artifact:** `artifact_code_review_20260727_v3` at `sha256:535dcf54…`
**Severity/Priority:** low
**Workstream:** F — contract tests
**Model:** sonnet

#### Context

`lineage/model.py:1153` defaults `attempt_ids` to `[]`, and `:1202` skips the
case-scope check when there are no attempts. That branch is the documented route
for out-of-pipeline code movement and was exercised for real during the v3
audit — and it has no test. The branch existed at v2 and went unflagged.

#### What to do

Add an E2E asserting the full route: a graph whose `current_refs` lag the tree →
attemptless `manual_hotfix` with an integration run and receipt → `current_refs`
advances → a previously `stale` re-review preflight now returns `complete` → **no
case outcome changed and no attempt was created**.

That last assertion is the point of the test.

#### Scope
- Files: none outside tests
- Tests: `tests/test_lineage_v4_routing_contract.py`
- New files: none

#### Definition of Done
- [ ] The E2E covers movement → head advance → unblocked review
- [ ] It asserts no case outcome changed and no attempt exists afterwards
- [ ] It asserts a missing integration run/receipt/digest is rejected
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases
- If IMPL-7 lands first, empty `case_ids` becomes legal — write the test against whichever rule is in the tree and say which.

#### Test scenarios
- **E2E:** as above.
- **Negative:** movement without the integration receipt is rejected.

#### Dependencies
- Blocked by: IMPL-7 (changes what the test asserts) — coordinate at integration
- Blocks: nothing

---

## Execution plan

Workstreams own their files exclusively. Each owns exactly one test file — do
not write into another workstream's.

### Round 1 (parallel)
- **Agent 1 — Workstream A: ingress admission** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5 — files: `lineage/ingress.py`, `tests/test_lineage_v4_review_ingress.py` — complexity: L — model: opus
- **Agent 2 — Workstream B: writer authority** — IMPL-6, IMPL-7, IMPL-8 — files: `lineage/model.py`, `lineage/cli.py`, `tests/test_lineage_v4_hardening.py` — complexity: L — model: opus
- **Agent 3 — Workstream C: snapshot exclusions** — IMPL-9 — files: `lineage/snapshot.py`, `tests/test_lineage_v4_validation.py` — complexity: S — model: sonnet
- **Agent 4 — Workstream D: skill instruction order** — IMPL-10 — files: `references/lineage-v4.md`, three SKILL.md, `tests/test_lineage_v4_code_product_contract.py` — complexity: S — model: opus

`references/lineage-v4.md` is touched by A (IMPL-4 locator paragraph), B (IMPL-6
criterion, IMPL-7 movement procedure), C (IMPL-9 examples) and D (IMPL-10
order). **D owns the file.** Everyone else records the required paragraph in
their report and D applies it, or it lands in Round 3.

### Round 2 (parallel, after Round 1)
- **Agent 5 — Workstream E: case projection** — IMPL-11 — requires: B (CLI surface) — files: `lineage/projection.py` (new), `lineage/cli.py`, three review SKILL.md, `tests/test_lineage_v4_projection.py` — complexity: M — model: opus
- **Agent 6 — Workstream F: contract tests** — IMPL-12, IMPL-13 — requires: D (asserted skills), B (IMPL-7 rule) — files: `tests/test_lineage_v4_routing_contract.py` (new) — complexity: M — model: opus

### Round 3 (sequential) — integration
- Apply the `references/lineage-v4.md` paragraphs Rounds 1–2 deferred to D's file
- Resolve the `impl-verify/SKILL.md` overlap between IMPL-10 (D) and IMPL-11 (E)
- Full suite, `./install.sh`, `lint`, and a real `snapshot` → `verify-snapshot` round trip
- `git diff --stat` review; changelog entry and version-bump proposal to the user

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1 | 4 parallel | 10 | L | opus, sonnet | none |
| 2 | 2 parallel | 3 | M | opus | Round 1 |
| 3 | 1 sequential | integration | M | opus | Round 2 |

## What this guide deliberately does not do

- **It closes no case.** Every card here is an attempt at best. `/impl-verify`
  on a real attempt is the only thing that can move any of these thirteen to
  `verified_resolved`, and nine of them have been waiting two audits for one.
- **It does not split `lineage/model.py`.** At 2100+ lines it needs it, and the
  v3 audit says so, but doing it in the same round as IMPL-6's writer changes
  would make both unreviewable. Next iteration.
- **It does not touch the `merge-reviews` `Match` column gap** or the
  not-graph-nodes status of `legal-review` / `vault-review`. Both are recorded
  in Known Issues and neither is a v3 case.
