# Implementation Guide — Code review v5 remediation

- **Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`
- **Generated:** 2026-07-28
- **Severity filter:** low (all 16 findings became cards)
- **Toolkit version:** 1.22.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_v5_planning_20260728` / `artifact_v5_plan_20260728`
- **Based on:** source artifacts `art_code_review_v5_20260728` at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`; graph frontier `evt_272591e1dc7cdf1e784d4cfc`. Not a merged review — one raw source receipt only.
- **Cases:** `case_90ded47282637a0fc9000cb4`, `case_fc74fd0276d61a22b0baf5e2`, `case_8b8803ac6f63ef2cfee25bde`, `case_8649476f85e85e6bd722eb35`, `case_d1fa0471f47501c5e1be7fb8`, `case_369f4aefa244ccb875e17e18`, `case_a3cdecf0dc328dfdf46bfea2`, `case_5914e0e9bfbcdae01c0351c9`, `case_9e987f16332f253db77146b3`, `case_e62765376dd99d6fec794b3e`, `case_8d66cd3c051904aa0f6b7fdf`, `case_d4b857a4dd58641ef91438b5`, `case_65e5d1a4174a939a0f61f6b4`, `case_7320c2b3179dc25f9c0526eb`, `case_455dd908d327f9933de929f4`, `case_544360841d535bf5075f8e5f` — each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** Plans the remediation of all 16 findings that code review v5 observed in the claude-skills review-driven toolkit at `sha256:756ac186…` — the non-atomic graph genesis, three unrun write-path checks in `lineage/model.py`, the absent absence-tests for the two newest shared references, the unbudgeted 166 KB `SKILL.md`, the ungated branch coverage, and the hand-maintained enumerations that drifted — grouped into nine independent workstreams whose scope is exactly what the source findings table named.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md` at content digest `sha256:b7a3e37212bd73bdec85e71e50215aebfd65e7fc70c1e8fcfd361411104a0d89`, audited ref `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a` (content-addressed worktree digest, not a commit)
- **Retrieval terms:** review lineage graph atomic genesis; write-time locator binding; `recorded_at` parent-chain clock; shared-reference absence test; `SKILL.md` byte budget; branch-coverage `fail_under` and diff coverage; merged findings `Match` column; hand-maintained enumeration drift

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A stated byte budget for `SKILL.md`, with a named overflow target | IMPL-8 | `references/claude-md-template.md` (or the shared budget reference it names) | IMPL-8; every future skill author |
| Per-area `references/` files a skill cites instead of inlining | IMPL-8 | `references/` + `conversion-review`, `legal-review`, `ux-review` | IMPL-8; `legal-review` and `ux-review` follow the shape `conversion-review` sets |
| Absence test over every `*/SKILL.md` for a shared-reference citation | IMPL-6 | new `tests/test_shared_reference_integrity.py` | IMPL-6, IMPL-12 (same file, same workstream) |
| Write-to-temp-then-rename for a tool's output artifact | IMPL-16 | `design-prototype/tools/dump-frames.js` | IMPL-16 |
| Parent-chain clock check at append time only | IMPL-5 | `lineage/model.py` `seal_event` / `_append_event` | IMPL-5 |

**Note:** none of these patterns crosses a workstream boundary, so no cross-workstream ordering
follows from this table. IMPL-13's re-derivation check (workstream G) follows the absence-test
shape, but the shape already exists in `tests/test_lineage_v4_artifact_names.py`, so G does not
wait on C.

---

## Workstream A — Write-path trust checks in the ledger writer

**Attempt:** attempt_v5_a_write_path
**Hypothesis ID:** hyp_4d7f3832b238695d — sha256:4d7f3832b238695dbe271fb1f840c5b9cc4b0fb6b0a435b982e8d94a7d24ca97
**Root cause digest:** sha256:530645067c03328ffe7e124f15417e9dc7b016a5624bca58ec92f11c06d5c12b

**Hypothesis:** Run each cross-record check at the moment of the append that makes it authoritative - the bootstrap batched with its receipt, the locator bound against the ref set, the clock compared to the parents, and the refusal set on the one writer callers can reach - so no append is accepted on a check the writer merely deferred.

**Root cause:** The writer layer validates an event's own payload where it is constructed but defers or omits every check that involves a second record, so genesis, locators, timestamps and the provenance boundary are each trusted rather than verified at write time.

**Files this workstream owns exclusively:** `lineage/model.py`, `lineage/ingress.py`,
`lineage/__init__.py`, `tests/test_lineage_v4_bootstrap.py`, `tests/test_lineage_v4_hardening.py`.
No other workstream in round 1 may touch them.

### IMPL-1: Make graph genesis one transaction

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#1
**Case ID:** `case_90ded47282637a0fc9000cb4`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ❌ critical
**Workstream:** A — Write-path trust checks in the ledger writer
**Model:** opus

#### Context

`ingest_review` (`lineage/ingress.py`) bootstraps an empty ledger and then appends its receipt
as **two separate transactions**. The dry-run added by an earlier attempt —
`build_graph([*bootstrap_events, seal_event(event, …)])` — closed the malformed-input half:
invalid findings are now rejected before anything is written. The remaining half is a race,
not a validation-ordering problem. `init_ledger` (`lineage/model.py`) takes the bootstrap
lock, writes `project_registered` + `repository_registered` through its recovery journal, and
**releases the lock when it returns**. `ingest_review` then calls `append_event` with
`append_heads = (repository_event["event_id"],)`. A competitor that appends in that gap makes
the receipt raise `StaleGraphHead`; the function returns `appended: false` while both
bootstrap events sit on disk. A `LedgerError` from the postflight `lint` produces the same
state. On an append-only ledger the recovery is manual.

**Two attempts have already failed on this case, both hypothesising that validation ordering
was the cause.** Read `python3 references/lineage-v4.py project-cases --root . --case-id
case_90ded47282637a0fc9000cb4` before starting: the anti-loop guard compares
`hypothesis_digest` and `root_cause_digest` across attempts sharing a case, and this
workstream's digests are already different from both. Do not re-litigate ordering.

#### What to do

1. Extend the existing initialization transaction so the review receipt is journaled and
   committed **with** the two bootstrap events, rather than after them. `init_ledger` already
   writes a checked batch through a durable recovery journal (`_recover_initialization_locked`,
   `recover-init`); the mechanism to reuse is that batch, not a new one.
2. Keep the bootstrap lock and the ledger lock held across the whole sequence, so no competitor
   can land between genesis and the receipt.
3. If batching the receipt turns out to be structurally impossible, the accepted alternative is
   a rollback: when the receipt append raises `StaleGraphHead` or `LedgerError`, remove the two
   bootstrap events written by *this* call before returning `appended: false`. Choose one route
   and say in the code comment why the other was not taken.
4. `recover-init` must keep working for a journal left by the new batch shape — including one
   that now contains three events.

#### Scope

- Files: `lineage/model.py` (`init_ledger`, `_expected_initialization_events`, the
  initialization journal and its recovery), `lineage/ingress.py` (`ingest_review`, the
  `if bootstrapping:` block around the `init_ledger` call)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A test drives the interleaving directly: after the bootstrap events would have been
      written, a competing append lands, and the ingress returns non-`complete` with
      **zero** event files on disk — no `project_registered`, no `repository_registered`
- [ ] The same assertion holds when the failure is a `LedgerError` from the postflight `lint`
      rather than a `StaleGraphHead`
- [ ] A successful bootstrap ingest still produces exactly `project_registered`,
      `repository_registered` and `review_ingested`, in that parent order, with one head
- [ ] `recover-init` recovers an interrupted journal of the new shape and returns the same
      structured result it does today
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- An interruption **inside** the new batch — the journal must be replayable, and a partial
  replay must not leave a receipt without its bootstrap or vice versa
- A second `ingest-review` against an already-initialized ledger must still return the existing
  events (`_initialization_inputs_match`) rather than `LEDGER_ALREADY_INITIALIZED`
- A legacy-bootstrap journal present at call time still raises before anything is written
  (`_raise_if_legacy_bootstrap_pending` is called three times today — keep all three)

#### Test scenarios

- **Unit:** `init_ledger` with an extra event in the batch → journal contains all events;
  replay produces the identical digests
- **Integration:** two `ingest_review` calls racing on one root — one wins with three events,
  the loser leaves zero new files and returns `stale`
- **Integration:** `ingest_review` whose postflight `lint` is forced to fail → zero files

#### Dependencies

- Blocked by: none
- Blocks: IMPL-7 (workstream I splits `ingest_review`, which this card restructures)

---

### IMPL-2: Bind the document locator where the artifact's bytes are bound

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#2
**Case ID:** `case_fc74fd0276d61a22b0baf5e2`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Write-path trust checks in the ledger writer
**Model:** opus

#### Context

`register_finalized_artifact` (`lineage/model.py`) digests the file and compares it to
`payload.content_digest`, then calls `append_event`. It never validates the event's
`document_ref` **revision**, so an artifact recorded at a revision absent from the graph is
accepted. Every guide, report and receipt enters this way — including this guide.

Three earlier rounds named "the two remaining bare sites" and looked at the wrong place. The
bare `validate_document_ref` inside `_apply_artifact` (`lineage/projection_handlers.py`) is on
the **projection** path: binding there would retro-validate every historical locator on every
`load_graph`, and events are immutable, so it must stay bare. The contract says this in as many
words — *"Binding is a write-time admission check only"* (`## Immutable references` in
`references/lineage-v4.md`). The gap is the write-time site.

#### What to do

1. In `register_finalized_artifact`, beside the existing digest check, call `bind_document_ref`
   (`lineage/locator.py`) with the event's own `payload.ref_set` and the repository keys the
   graph holds. `lineage/ingress.py` already calls it — follow that call's shape for how the
   `repo_keys_by_repo_id` map is assembled.
2. Loading the graph to obtain the repo keys is acceptable here; this is a write path that
   already takes a lock. Do not add a second projection pass on the read path.
3. Fail with the locator module's own error rather than inventing a new reason string.

#### Scope

- Files: `lineage/model.py` (`register_finalized_artifact`)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `register_finalized_artifact` rejects an `artifact_registered` event whose
      `document_ref` revision is not the `head` of one of its own `ref_set` entries, and
      rejects one whose repository key is not a registered `repo_key`
- [ ] A valid registration at a matching revision still succeeds, and every existing test that
      registers an artifact still passes unchanged
- [ ] `_apply_artifact` in `lineage/projection_handlers.py` is **unchanged** — a test or a
      comment states that binding on the projection path would retro-validate historical
      locators
- [ ] `load_graph` over the repository's own `.review-lineage/v4/` still returns `complete`
      (`python3 references/lineage-v4.py lint --root .`)
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- A monorepo ref set with several entries: the locator carries no component, so binding fixes
  repository and revision only — do not tighten beyond what `bind_document_ref` documents
- An artifact whose `ref_set` head is a content-addressed worktree digest rather than a
  `git:` sha — both spellings must bind
- **This guide's own registration** is the shape most likely to break: an artifact registered
  at the source review's ref set while living in a tree that has moved. After this card lands,
  such a registration is refused unless the locator revision equals the artifact's own
  `ref_set` head. Confirm the repository's existing guides still lint.

#### Test scenarios

- **Unit:** event with `document_ref` at a revision absent from its `ref_set` → refused, no
  event file created
- **Unit:** event with a repository key that is not registered → refused
- **Integration:** register a real finalized file at a matching revision → appended, `lint`
  complete

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-3: Put the provenance refusal behind the name callers reach

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#3
**Case ID:** `case_8b8803ac6f63ef2cfee25bde`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Write-path trust checks in the ledger writer
**Model:** opus

#### Context

The append path is three layers. `append_event` carries only the `verification_recorded`
refusal; `append_lifecycle_event` carries the real `PROVENANCE_EVENT_WRITERS` refusal set;
`write_unchecked_event` exists for the divergent-worktree case. `lineage/__init__.py` exports
`append_event` in `__all__` — so the public middle layer is half-guarded, and a new in-tree
caller reaching for the obvious public name bypasses the boundary silently. The docstring says
this is deliberate, which makes it a documented hazard rather than a guarded one.

The report gives two routes and names the cheaper one.

#### What to do

1. Prefer the cheap route: drop `append_event` from `lineage/__init__.py` `__all__` and export
   `append_lifecycle_event` as the public writer.
2. Before doing that, **find all occurrences** — grep the whole repository for `append_event`,
   including `tests/`, `lineage/cli.py`, `lineage/ingress.py` and `lineage/legacy_bootstrap.py`.
   Every in-tree caller that is genuinely writing an ordinary lifecycle event moves to
   `append_lifecycle_event`; a caller that must bypass the refusal set uses
   `write_unchecked_event` and says why in one line.
3. If a caller turns up that can use neither, that is the signal to take the other route
   instead — move the refusal set down into `append_event` and give the test harness the
   explicit internal writer. Record which route was taken and why.

#### Scope

- Files: `lineage/__init__.py`, `lineage/model.py`, `lineage/ingress.py`,
  `lineage/legacy_bootstrap.py`, `lineage/cli.py` (call sites only)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The public surface has exactly one un-caveated append writer; whichever name remains in
      `__all__` carries the full `PROVENANCE_EVENT_WRITERS` refusal set
- [ ] A test asserts the **absence** of the bypass across the package: no module under
      `lineage/` imports the unguarded writer except the ones explicitly named in the test,
      and that exception list is asserted by containment, never by an equality against a count
- [ ] A caller attempting `verification_recorded`, `review_ingested`, `review_merged`,
      `integration_recorded`, `artifact_registered`, `project_registered` or
      `repository_registered` through the public writer gets
      `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:<type>:<command>`
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- `write_unchecked_event` must keep working for the divergent-worktree case it exists for
- Removing a name from `__all__` does not remove the attribute; the test must assert the
  boundary, not just the export list
- The refusal table in `references/lineage-v4.md` (`### Which events the generic writer may
  emit`) names `append` — the **CLI subcommand**, not the Python function. Do not rename it.

#### Test scenarios

- **Unit:** each of the six provenance-establishing event types through the public writer →
  refused by name
- **Unit:** an ordinary `run_recorded` through the public writer → appended
- **Integration:** the full pipeline (`ingest-review` → plan → attempt) still runs end to end

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-5: Reject an append whose `recorded_at` precedes its parents

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#5
**Case ID:** `case_d1fa0471f47501c5e1be7fb8`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Write-path trust checks in the ledger writer
**Model:** opus

#### Context

`seal_event` (`lineage/model.py`) does `raw.setdefault("recorded_at", utc_now())` and
`validate_envelope` checks the value against `RFC3339_PATTERN` — shape and nothing else. The
parents are already loaded for the CAS check, so the comparison is available and unused.

**Three parent→child inversions exist on this ledger today**: `evt_v4_verify_run` at
`09:00:12Z` under a parent at `09:41:00Z`, `evt_v4_plan_artifact` at `21:30:01Z` under
`21:35:00Z`, and the v5 movement run at `07:27:00Z` under a parent stamped `09:00:12Z`. Two
came from hand-authored events written in local wall-clock time labelled `Z`. The v5 audit
sorted the ledger by `recorded_at`, reconstructed a false history, and only caught it by
falling back to the parent chain.

#### What to do

1. In the append path where the parent events are already in hand, reject an event whose
   `recorded_at` is strictly earlier than the maximum `recorded_at` of its parents. Use a named
   reason string in the module's existing style.
2. Consider refusing a caller-supplied `recorded_at` outright for the writers the pipeline
   uses — `setdefault(…, utc_now())` already produces the correct value. If you keep the
   caller-supplied field, say in a comment which callers legitimately need it.
3. **This check is write-time only.** Do not add it to `validate_envelope`, `build_graph`,
   `load_graph` or any projection handler: three inversions already exist on this ledger, and
   a load-time check would make the repository's own graph invalid and every historical event
   unreplayable.

#### Scope

- Files: `lineage/model.py` (`seal_event` and/or the internal append that holds the parents)
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] An append whose `recorded_at` precedes the maximum of its parents' is refused with a
      named reason and writes no file
- [ ] An append with equal timestamps is **accepted** — same-second events are ordinary
- [ ] `python3 references/lineage-v4.py lint --root .` still returns `complete` on this
      repository's ledger, with its three existing inversions intact and unmodified
- [ ] A test loads a graph containing a parent→child inversion and asserts it still projects,
      so the check is provably write-time only
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- A genesis event has no parents — nothing to compare, must still append
- Multiple parents (a reconciliation): compare against the **maximum**, not the first
- Timezone spellings: `RFC3339_PATTERN` already fixes the shape; compare parsed instants, not
  strings, or `+00:00` and `Z` will order wrongly
- Clock skew between two worktrees is a real state and the refusal will surface it — the error
  must say which parent it lost to, or the operator cannot act on it

#### Test scenarios

- **Unit:** child stamped one second before its parent → refused; equal → accepted; later →
  accepted
- **Unit:** two parents, child later than one and earlier than the other → refused
- **Integration:** `build_graph` over an inverted pair → succeeds (projection unaffected)

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream B — The snapshot exclusion narrowing guard

**Attempt:** attempt_v5_b_exclusions
**Hypothesis ID:** hyp_21f11646581b90f8 — sha256:21f11646581b90f8e0599f2c3d13ebda2036d54d6f66d7d72ffac30f01e2ad37
**Root cause digest:** sha256:2ac79d7cf6618ba6d72fae52437a1e4fb36fd99e5f7c04d3d6537a82e2d686f8

**Hypothesis:** Prove the union invariant with a negative test that tries every route a caller has to narrow `DEFAULT_EXCLUSIONS` and asserts each one fails, so the working behaviour is carried by an attempt and guarded against silent regression rather than resting on a movement record.

**Root cause:** The defect was repaired by code that arrived through an attemptless movement record, and the only test covering exclusions asserts the positive union, so nothing on the graph or in the suite holds the narrowing refusal.

**Files this workstream owns exclusively:** `lineage/snapshot.py`,
`tests/test_lineage_v4_validation.py`.

### IMPL-4: Guard `DEFAULT_EXCLUSIONS` against narrowing, by an attempt

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#4
**Case ID:** `case_8649476f85e85e6bd722eb35`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — The snapshot exclusion narrowing guard
**Model:** sonnet

#### Context

**Read this card's premise before writing code: the defect is absent at this ref.**
`_normalise_exclusions` (`lineage/snapshot.py`) already unions caller exclusions with
`DEFAULT_EXCLUSIONS` and a caller cannot narrow them. The case is open for a reason that is
about the graph, not the code: both prior attempts failed, and the working code arrived through
an **attemptless movement record**, which `references/lineage-v4.md` says never stands in for
work. Closing it on movement-delivered code would be exactly the substitution the contract
forbids.

So this card's job is to carry the behaviour on a real attempt and leave a guard behind. The
suite has one positive test — `test_the_run_exclusions_really_leave_the_reports_outside_the_tree`
in `tests/test_lineage_v4_routing_contract.py`, which asserts a union containing two added
paths. There is **no test that narrowing fails**. That absence is the durable work.

#### What to do

1. Read `_normalise_exclusions` and enumerate every route a caller has to try to narrow the
   defaults: an empty list, `None`, a list that omits a default, a list containing only some
   defaults, a value that normalizes to a default's prefix, an absolute path, a `..` segment,
   and a differently-spelled separator.
2. Write one test per route asserting the result **still contains every member of
   `DEFAULT_EXCLUSIONS`**, or is rejected outright where the input is invalid. Assert
   containment (`assertLessEqual` on sets), never equality against a hard-coded tuple — an
   equality assertion would need editing every time a default is added, and this repository has
   already recorded that lesson.
3. **Mutation-check the new tests.** Break `_normalise_exclusions` so it replaces rather than
   unions, confirm the new tests fail, restore. A test that passes against the broken version
   is either vacuous or aimed at the wrong target; re-read this card's DoD before rewriting it.
4. Change production code only if step 1 finds a route that does narrow. If nothing narrows,
   say so plainly in the implementation report — "no production change required, the invariant
   holds and is now guarded" is the honest outcome, not a failure.

#### Scope

- Files: `tests/test_lineage_v4_validation.py` (new test class), `lineage/snapshot.py` (only if
  a narrowing route is actually found)
- New files: none
- Dependencies: none
- **Do not touch `tests/test_lineage_v4_routing_contract.py`** — workstream G owns it this
  round. The existing positive test there stays as it is.

#### Definition of Done

- [ ] At least one test per enumerated narrowing route, each asserting `DEFAULT_EXCLUSIONS` is
      a subset of the result or that the input is rejected
- [ ] Every assertion is a containment, not an equality against a hard-coded exclusion list
- [ ] The mutation probe is performed and its result recorded in the implementation report:
      which mutation, which tests failed, restored
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- `.claude/worktrees` contains a separator, so it names one location; `.git` does not, so it is
  excluded at any depth — the tests must cover both forms
- A caller passing `DEFAULT_EXCLUSIONS` itself must not produce duplicates that change the
  manifest
- `.review-lineage` has no admission route at all by design; assert that too

#### Test scenarios

- **Unit:** `_normalise_exclusions([])`, `(None)`, `([".git"])`, `(["docs"])` → each result
  contains all five defaults
- **Unit:** absolute path and `..` segment → rejected
- **Integration:** a full `snapshot` with caller exclusions still excludes `.review-lineage`
  and `__pycache__`

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream C — Absence tests for the shared-reference mechanism

**Attempt:** attempt_v5_c_reference_guards
**Hypothesis ID:** hyp_937acbfdfa6c3360 — sha256:937acbfdfa6c336099fbe5c3eb861de50f1daa61553458ccc524019dd3764ad4
**Root cause digest:** sha256:2e367ebffbc9b8b0c9042ac40994772240356f846b328fe5825e2194230c6d1f

**Hypothesis:** Assert the shared-reference mechanism by absence across every file that could hold the pattern - the citation in each `*/SKILL.md` and the inner `references` symlink in each skill directory - so a skill added or checked out without them fails a test instead of failing silently.

**Root cause:** Both mechanisms were verified by hand at the moment they were introduced and nothing in the suite or the installer asserts them afterwards, so a missing citation or a materialized symlink leaves a clean `git status` and a passing build.

**Files this workstream owns exclusively:** `install.sh`, new
`tests/test_shared_reference_integrity.py`.

### IMPL-6: Absence tests for the two newest shared references

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#6
**Case ID:** `case_369f4aefa244ccb875e17e18`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Absence tests for the shared-reference mechanism
**Model:** sonnet

#### Context

`references/untrusted-content.md` spans 16 skills and `references/version-display.md` all 17.
Both were verified by hand at the v5 audit and by hand again in the verify report. Nothing
fails when a skill added tomorrow carries no citation, or when the version-display line
re-drifts into a second variant — which is the exact five-variant decay 1.22.0 undid.

This repository's own documented guard for a multi-site fix is *an absence test across every
file that could hold the pattern*, and `tests/test_lineage_v4_artifact_names.py` already
implements that shape for the naming rule. Follow it.

#### What to do

1. Create `tests/test_shared_reference_integrity.py`.
2. Test one: every directory holding a `SKILL.md` cites `references/untrusted-content.md`,
   except the stated exclusion `kickstart`. Express the exclusion as a **named set with its
   reason**, and assert `citing_skills ⊇ all_skills - EXCLUSIONS` — the containment direction,
   never equality against a hard-coded 16. `tests/test_lineage_v4_planning_window.py` shows why
   this repository asserts containment rather than equality.
3. Test two: every `SKILL.md` cites `references/version-display.md`, and the citation **line**
   hashes to exactly one value across all of them. Collect the set of citation lines and assert
   its length is 1; report the offending files when it is not.
4. Read the skills from the repository root by globbing `*/SKILL.md`. Do **not** resolve
   `{skill}/references/…` — see the worktree warning under IMPL-12.
5. **Mutation-check both tests**: delete one citation, confirm the failure names the file,
   restore; change one version-display line, confirm the variant count fails, restore. Record
   the probe in the implementation report.

#### Scope

- Files: new `tests/test_shared_reference_integrity.py`
- New files: that one
- Dependencies: none

#### Definition of Done

- [ ] A skill directory added without an `untrusted-content.md` citation fails, and the failure
      message names the directory
- [ ] The `kickstart` exclusion is expressed as a named constant carrying its stated reason,
      and adding a second exclusion requires editing that constant rather than a count
- [ ] Both assertions are containment-direction; no test contains the literals `16` or `17` as
      an expected skill count
- [ ] A second version-display citation variant fails the test and the message names both files
- [ ] Mutation probe performed and recorded for both tests
- [ ] `python3 -m unittest discover -s tests -t .` passes; `ruff` and `mypy` clean

#### Edge cases

- A skill's citation may appear more than once in one `SKILL.md` (the version-display citation
  sits beside a per-skill `**Display target:**` clause) — count distinct **files**, not hits
- The per-skill `**Display target:**` clause is deliberately different in every skill; it must
  not be folded into the hashed citation line
- A future skill directory with no `SKILL.md` is not a skill and must not be counted

#### Test scenarios

- **Unit:** with all 17 present → passes, and the discovered skill count is reported in the
  failure message only
- **Unit (mutation):** remove `references/untrusted-content.md` from one `SKILL.md` → fails
- **Unit (mutation):** reword one version-display citation → variant count 2 → fails

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-12: Verify the inner `references` symlinks in the installer and in a test

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#12
**Case ID:** `case_d4b857a4dd58641ef91438b5`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — Absence tests for the shared-reference mechanism
**Model:** sonnet

#### Context

`install.sh` links the 17 skill directories into `~/.claude/skills/` and `~/.codex/skills/`,
and never checks the inner `{skill}/references` symlink that makes every shared rule resolve.
A checkout with `core.symlinks=false` materializes all 17 as 13-byte regular files containing
`../references`, with the index still at mode 120000 — and **`git status` reports clean**. So
`untrusted-content.md`, `lineage-v4.md`, `review-areas.md` and `version-display.md` silently
stop resolving inside every skill while nothing looks wrong. The project's own Gotchas call
this failure silent and name `[ -L {skill}/references ]` as the check; no code and no test runs
it.

#### What to do

1. Add the check to `install.sh` — it already iterates exactly those directories in the
   `for skill in "$REPO_DIR"/*/` loop. For each directory holding a `SKILL.md`, verify
   `[ -L "$skill/references" ]` and that it resolves. Fail loudly, listing every broken skill
   and printing the repair command.
2. Add a test asserting `Path(skill, "references").is_symlink()` for every directory holding a
   `SKILL.md`. Put it in `tests/test_shared_reference_integrity.py` beside IMPL-6's tests.
3. **The worktree trap — read this before running the check.** Claude Code's
   `isolation: "worktree"` produces exactly the `core.symlinks=false` checkout described above:
   two agents in one earlier round reported all 17 links materialized as 13-byte regular files
   for a repository that is completely correct. Inside a worktree this check reports 17
   failures for a healthy repo, and an agent that "fixes" it commits 17 regular files over 17
   symlinks. So: the test must **detect the worktree checkout and skip with a stated reason**
   (compare the working-tree entry against the index mode, or check for a `.git` *file* rather
   than a directory), and its docstring must say the check is main-tree only. Verify the real
   state from the main tree, not from your worktree.

#### Scope

- Files: `install.sh`, `tests/test_shared_reference_integrity.py`
- New files: none beyond IMPL-6's
- Dependencies: none

#### Definition of Done

- [ ] `install.sh` fails with a non-zero exit and a per-skill list when any `{skill}/references`
      is not a resolving symlink, and prints the repair command
- [ ] `install.sh` still succeeds and links all 17 when the tree is healthy
- [ ] A test asserts the symlink for every directory holding a `SKILL.md`
- [ ] That test **skips**, with a message naming the reason, when it detects a
      `core.symlinks=false` / worktree checkout — verified by running the suite inside a
      worktree and confirming a skip rather than 17 failures
- [ ] The skip path is documented in the test's docstring so a future agent does not "repair"
      the symlinks from inside a worktree
- [ ] `python3 -m unittest discover -s tests -t .` passes in the main tree; `ruff` and `mypy`
      clean

#### Edge cases

- `uninstall.sh` must not start removing inner links — it removes only symlinks pointing into
  this repo from the two install locations, and that boundary is unchanged
- A skill directory with a `SKILL.md` but no `references` symlink at all (a genuinely new
  skill) must fail, not skip
- `SKIP_CLAUDE` / `SKIP_CODEX` must keep working; the reference check is about the repo, not
  the install target, so it runs regardless

#### Test scenarios

- **Unit:** all 17 symlinks present → passes
- **Unit:** one replaced by a regular file in a temp copy of the tree → fails, naming it
- **Integration:** `./install.sh` on a healthy tree → exit 0, 17 linked; on a tree with a
  materialized reference file → non-zero with the repair command

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream D — Context byte budgets

**Attempt:** attempt_v5_d_byte_budgets
**Hypothesis ID:** hyp_2d67f943bf65c362 — sha256:2d67f943bf65c36285c321ddb8f53143b67d74d770cdf7da63b20490472cc26b
**Root cause digest:** sha256:ab3366cacac67678bc8388fa15e7a00ef920015442e02bfee329b856c81ede12

**Hypothesis:** Apply to `SKILL.md` the mechanism that already worked for `CLAUDE.md` - a byte budget stated with its justification plus a named overflow target - and calibrate the existing cap against measured per-round growth, so the files with the largest per-invocation cost are the ones the toolkit measures.

**Root cause:** The toolkit states a byte budget only for `CLAUDE.md`, the artifact it calls its largest per-session cost, while the four `SKILL.md` files that each exceed that cap have no budget at all and the cap itself was never sized against the growth the process maintaining the file produces every round.

**Files this workstream owns exclusively:** `references/claude-md-template.md`,
`references/post-report-apply.md`, `conversion-review/SKILL.md`, `legal-review/SKILL.md`,
`ux-review/SKILL.md`, and any new `references/*.md` this workstream creates.
**It must not touch `CLAUDE.md`** (workstream G owns it) or
`tests/test_lineage_v4_routing_contract.py` (workstream G owns it).

### IMPL-8: Give `SKILL.md` a byte budget, then split the three largest by area

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#8
**Case ID:** `case_5914e0e9bfbcdae01c0351c9`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — Context byte budgets
**Model:** opus

#### Context

`references/claude-md-template.md:10` sets a hard cap of **40,000 bytes** on `CLAUDE.md` and
argues the number from measured per-line cost. No equivalent budget exists for a `SKILL.md`.
Measured at this ref: `conversion-review/SKILL.md` **166,391** bytes (4.2× that cap and the
single largest per-invocation context cost in the repository), `legal-review` **78,578**,
`ux-review` **72,034**, `start-impl` **69,474**; the 17 total **665,211**. v4 rated a 56 KB
`CLAUDE.md` medium, the fix worked, and nothing measures the artifacts three to four times
bigger.

The mechanism that already worked is the one to reuse: a cap stated in bytes with a written
justification, plus a named overflow target. `conversion-review` is 28 areas in one file and
the skill already accepts an area-number argument, so loading only the requested areas is a
change to *where the text lives*, not to what the skill does.

#### What to do

1. **State the budget** in the same place and unit as the `CLAUDE.md` cap —
   `references/claude-md-template.md` — or, if a shared budget reference reads better, create
   one and have the template cite it. Argue the number from the measurements above, the way the
   existing "Why bytes, and why this number" section argues its own. Name the overflow target:
   per-area `references/` files the skill cites.
2. **Split `conversion-review` first**, because it sets the shape the other two follow. Move
   the per-area checklists into `references/` files the skill cites per area, so an invocation
   loads the procedure plus the areas it was asked for. Keep the file's identity intact:
   frontmatter, trigger phrases, procedure, output format, and every cross-cutting rule stay in
   `SKILL.md`.
3. Apply the same shape to `legal-review` and `ux-review`.
4. **`start-impl` is out of scope for the split** and this is deliberate: it is a pipeline skill
   whose whole body is one procedure, not an area list, so the mechanism above does not apply to
   it. State that in the budget text as a named exception with its reason, rather than leaving
   the fourth over-cap file unexplained.
5. Run `./install.sh` afterwards and confirm the new `references/` files resolve through each
   skill's inner `references` symlink.

#### Scope

- Files: `references/claude-md-template.md`, `conversion-review/SKILL.md`,
  `legal-review/SKILL.md`, `ux-review/SKILL.md`
- New files: `references/` per-area files (names your choice; keep one naming scheme across the
  three skills and state it)
- Dependencies: none
- **Hard constraint:** the routing-preflight section, the untrusted-content citation, and the
  version-display citation must stay in each `SKILL.md` **verbatim**.
  `tests/test_lineage_v4_routing_contract.py` pins those sentences in `conversion-review` and
  `ux-review` (see `GRAPH_TOUCHING_SKILLS` and `CARVE_OUT_BY_SKILL` in that file), and
  workstream G owns that file this round. If a move genuinely requires editing it, stop and
  surface it as a blocker instead of editing.

#### Definition of Done

- [ ] A byte budget for `SKILL.md` is stated in bytes, with a justification derived from the
      measured figures, and names its overflow target
- [ ] `conversion-review/SKILL.md`, `legal-review/SKILL.md` and `ux-review/SKILL.md` are each
      at or under the stated budget, measured with `wc -c`
- [ ] The exception for `start-impl` is written down with its reason
- [ ] Every moved area is reachable: for each of the 28 conversion areas, the 24 legal areas
      and the 18 UX areas, the `SKILL.md` cites exactly one `references/` file and that file
      exists
- [ ] Content is **moved, not summarized** — verify with a set-difference of area headings
      between the pre-change file and the union of `SKILL.md` + its new references, and report
      it as zero, the way the `CLAUDE.md` overflow was verified
- [ ] `python3 -m unittest discover -s tests -t .` passes with no edit to
      `tests/test_lineage_v4_routing_contract.py`
- [ ] `./install.sh` runs clean and the new references resolve inside each skill

#### Edge cases

- Each skill dir's `references -> ../references` symlink is what makes `references/foo.md`
  resolve; a new file must live in the **top-level** `references/`, not inside a skill
- A skill invoked with no area argument still needs to know which areas exist — keep the area
  **index** in `SKILL.md` and move only the checklists
- `conversion-review` and `ux-review` are graph-touching skills; their routing and ingress
  rules are not per-area content and must not move
- Two skills naming the same area (`ux-review` and `conversion-review` both cover
  above-the-fold economics) still get their own files — the ownership fence between skills is
  documented and must not be blurred by a shared file

#### Test scenarios

- **Unit:** `wc -c` on each of the three files ≤ the stated budget
- **Unit:** existing exact-string tests over the three skills pass unchanged
- **Integration:** run `/conversion-review 11,16,22` end to end against a fixture and confirm
  the three areas' checklists are reachable through the cited references

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-10: Calibrate the `CLAUDE.md` cap against measured per-round growth

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#10
**Case ID:** `case_e62765376dd99d6fec794b3e`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — Context byte budgets
**Model:** opus

#### Context

`CLAUDE.md` is **39,994 bytes** against a 40,000-byte hard cap — **6 bytes** of headroom, down
from the 48 the verification run measured. The mandatory post-report update of that
verification consumed 42 of them, and the v5 audit's own mandatory update had to fit in 6. A
cap that the process maintaining the file breaches every cycle is not calibrated: it forces a
curation pass per round instead of per quarter.

Two routes, and the card takes whichever the implementation argues for:

- raise the cap with a stated per-round growth allowance derived from measured update sizes; or
- state in the template that the mandatory post-report update spills to
  `docs/pipeline-notes.md` **by default** rather than by exception.

#### What to do

1. Measure the actual per-round growth first, from git history of `CLAUDE.md` across the last
   few review rounds. The number in the template must come from those measurements, not from a
   round figure — this repository has a `feedback` memory specifically about arbitrary limits.
2. Write the chosen route into `references/claude-md-template.md`, and if the route is
   spill-by-default, into `references/post-report-apply.md` as well, since that is the
   procedure that performs the mandatory update.
3. Whichever route is taken, the result must be that a post-report update of the measured
   typical size fits without a curation pass.

#### Scope

- Files: `references/claude-md-template.md`, `references/post-report-apply.md`
- New files: none
- Dependencies: none
- **Does not touch `CLAUDE.md`.** This card changes the policy, not the file; the file belongs
  to workstream G this round.

#### Definition of Done

- [ ] The per-round growth figure is measured from git history and the measurement is stated
      beside the number
- [ ] Either the cap carries an explicit growth allowance, or `post-report-apply.md` names
      `docs/pipeline-notes.md` as the default overflow target for the mandatory update — and
      the template says which
- [ ] The template's existing "Why bytes, and why this number" argument is updated rather than
      contradicted
- [ ] `python3 -m unittest discover -s tests -t .` passes — check whether any test pins the
      `40,000` literal before changing it
- [ ] The three skills that generate or update `CLAUDE.md` (kickstart, learn-project,
      session-wrap-up) all still cite the template and need no per-skill edit; if one does,
      say so rather than editing it silently

#### Edge cases

- A test may pin the cap sentence verbatim — grep for `40,000` and `40000` across `tests/` and
  every `SKILL.md` before editing
- Raising the cap without an allowance just moves the wall; the allowance is the point
- `docs/pipeline-notes.md` is the existing overflow target and already carries the v4 overflow;
  do not invent a second one

#### Test scenarios

- **Unit:** any exact-string test over the cap sentence still passes or is updated with a
  mutation probe
- **Integration:** apply a typical post-report update to a copy of `CLAUDE.md` and confirm it
  fits under the new rule

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream E — Gating the tier-2 numbers

**Attempt:** attempt_v5_e_coverage_gate
**Hypothesis ID:** hyp_d6d7be235549bed5 — sha256:d6d7be235549bed54c30b4ad75707abab18b467197385d12141d734bce8cb4ad
**Root cause digest:** sha256:5dd06d621a03af61b71afd7f30b5a3f9be4fa20859176b006e023f172990c4e0

**Hypothesis:** Gate the tier-2 numbers now that they exist: a `fail_under` set just below the measured total with the lower modules named, plus diff coverage on changed lines, which is the signal a package-wide floor cannot give.

**Root cause:** The coverage threshold was deliberately deferred because nothing had ever measured the package, and the deferral outlived its reason the moment the first report produced real figures.

**Files this workstream owns exclusively:** `pyproject.toml`, `.github/workflows/tests.yml`.

### IMPL-9: Set the coverage floor and add diff coverage

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#9
**Case ID:** `case_9e987f16332f253db77146b3`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — Gating the tier-2 numbers
**Model:** sonnet

#### Context

Tier 2 is measured but not gated. `[tool.coverage.report]` in `pyproject.toml` has no
`fail_under` — with a comment explaining that nothing had ever measured the package, so any
threshold would have been a habit — and `.github/workflows/tests.yml` runs `coverage report`
and gates nothing. `references/quality-feedback-loop.md` lists **both** branch coverage and
diff coverage as tier 2, and `references/review-areas.md:127` scores "thresholds not
configured" as medium by this project's own rule.

The reason to defer has expired: the first real figures exist. TOTAL **75.7%**,
`projection_handlers.py` **69.8%**, `legacy_bootstrap.py` **73.2%**, `resolver.py` **74.7%**.

#### What to do

1. Set `fail_under` slightly below the measured TOTAL — 73 is the honest choice the report
   names — and replace the deferral comment with the decision and its numbers.
2. Name the modules allowed to sit lower, with their measured figures and the reason each is
   below the floor (`legacy_bootstrap.py` serves one archival path and is never on a normal
   flow; `projection_handlers.py` arrived at 69.8% by being extracted, not by being tested less).
3. Add a **diff-coverage gate on changed lines** to the workflow. That is the signal that
   actually catches an untested new branch; a package-wide floor in a 4,000-statement package
   never will. Keep it a separate step from the plain test run, for the reason the workflow's
   own comment already gives — a coverage-tool problem must not read as a test failure.
4. Re-measure after landing and record the actual figures in the implementation report; do not
   copy the numbers above as if they were fresh.

#### Scope

- Files: `pyproject.toml` (`[tool.coverage.report]`), `.github/workflows/tests.yml`
- New files: none
- Dependencies: a diff-coverage tool if you add one — it belongs under
  `[project.optional-dependencies].dev` with a bound and a written reason, like `ruff` and
  `mypy`; prefer a stdlib/`coverage`-only approach if one is workable, since this repo values
  its dependency-free property

#### Definition of Done

- [ ] `fail_under` is set, the number is justified from the measured figures, and the old
      deferral comment is replaced rather than left contradicting the new value
- [ ] Running the suite below the floor fails; running it at the current level passes —
      demonstrate both
- [ ] Modules permitted below the floor are named with their figures and reasons
- [ ] A diff-coverage gate runs on `pull_request` and reports changed-line coverage; an
      uncovered new branch fails it — demonstrate with a scratch branch
- [ ] `python3 -m coverage run -m unittest discover -s tests -t . && python3 -m coverage report`
      passes locally
- [ ] Caches are directed outside the audited tree (`COVERAGE_FILE`, `--cache-dir`) — see the
      Tool & Workflow note in `CLAUDE.md`; a `.coverage` file left in the tree invalidates the
      next snapshot
- [ ] `ruff` and `mypy` clean

#### Edge cases

- A floor set at the current number makes the next honest refactor fail; set it *below*
- Diff coverage needs a base ref — on `push` to `main` there is no PR base, so scope the gate
  to `pull_request` or compute the base explicitly
- `__main__.py` is 0.0% and is a three-line entry point — exclude it explicitly rather than
  chasing it, and say so

#### Test scenarios

- **Integration:** temporarily lower a module's coverage → `coverage report` exits non-zero
- **Integration:** a PR adding an untested branch → diff-coverage step fails
- **Integration:** the current tree → all four gates pass in the workflow's own order

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream F — The regression verdict's missing sink

**Attempt:** attempt_v5_f_merge_match
**Hypothesis ID:** hyp_b5eab1ee5019577b — sha256:b5eab1ee5019577bfd77d90db987aae8dc8ce3175c955e5c4bac1df9ebfeb980
**Root cause digest:** sha256:2a0e8218662abc542a98a15ac4d8ba93f241fd92f89845ec75f9c7e658c91622

**Hypothesis:** Add `Match` to the merged findings schema and require every row to carry its source observation's verdict unchanged, so the regression flag survives the boundary where planning consumes reviews.

**Root cause:** The merged-report row schema was written from the columns a reader needs rather than from the columns the producers emit, so the `Match`/`Status` verdict the ingress defines has no sink at the merge boundary.

**Files this workstream owns exclusively:** `merge-reviews/SKILL.md`,
`tests/test_lineage_v4_merge.py`.

### IMPL-11: Carry `Match` through the merge boundary

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#11
**Case ID:** `case_8d66cd3c051904aa0f6b7fdf`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** F — The regression verdict's missing sink
**Model:** sonnet

#### Context

`merge-reviews/SKILL.md:232` defines the merged findings row as
`# / Source / ID / Canonical case IDs / Area / Severity / Location / Problem / Recommendation`
— **no `Match` column**. `extended-code-review/SKILL.md:244` emits `Match` and
`redo-code-review` emits `Status`, both carrying the `regression` verdict that
`### Root-review ingress` in `references/lineage-v4.md` defines as a distinct matching outcome
alongside `new`, `exact` and `related`. Merge is the boundary where planning consumes reviews,
so a regression flag is dropped exactly where it changes what gets prioritised.

This is distinct from the missing-source case (`case_373ae0f84de280040b83386e`) — that one is
the missing source, this is the missing sink.

#### What to do

1. Add `Match` to the merged findings table schema in `merge-reviews/SKILL.md` and to the
   worked example rows beneath it.
2. State the rule: each row carries its source observation's verdict **unchanged**. A row
   grouping several cases carries several verdicts; that is presentation grouping and still
   asserts nothing about case state — reuse the wording already used for the
   `Canonical case IDs` column so the two rules read as one.
3. Say where the value comes from: `extended-code-review`'s `Match` column, `redo-code-review`'s
   `Status` column, and `project-cases`' `last_ingress_match` where a source report predates the
   column. `NO_INGRESS_MATCH_RECORDED` is a legitimate cell value and must be printed with its
   reason rather than left blank — `references/lineage-v4.md` already requires exactly that of
   every `project-cases` consumer.
4. Add an exact-string test in `tests/test_lineage_v4_merge.py` pinning the new header, scoped
   between two anchors so a cross-reference elsewhere in the file cannot satisfy it. Mutation-check it.

#### Scope

- Files: `merge-reviews/SKILL.md`, `tests/test_lineage_v4_merge.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The merged findings schema carries `Match`, and every example row in the skill shows a
      value for it
- [ ] The skill states that the verdict is carried unchanged, and that a grouped row carries
      several verdicts without asserting anything about case state
- [ ] The skill names all three sources of the value and requires `NO_INGRESS_MATCH_RECORDED`
      to be printed with its reason rather than blank
- [ ] An exact-string test pins the new header row, scoped between anchors, and is
      mutation-checked: break the header, confirm the failure, restore
- [ ] `python3 -m unittest discover -s tests -t .` passes; no other skill's schema is edited

#### Edge cases

- A source report with no `Match`/`Status` column at all (an older review) — the cell says why,
  it does not guess `new`
- `merge-reviews` is presentation-only: adding a column must not create any route to a case
  operation, a `case_related`, or a closure
- The column must not be confused with case **outcome**; `Match` is an ingress verdict about an
  observation

#### Test scenarios

- **Unit:** the pinned header string is present and scoped
- **Unit (mutation):** remove `Match` from the header → the test fails
- **Integration:** merge two fixture reviews where one row is a `regression` → the verdict
  appears in the merged output

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream G — Hand-maintained enumerations

**Attempt:** attempt_v5_g_enumerations
**Hypothesis ID:** hyp_6b4bc66ad6f2f407 — sha256:6b4bc66ad6f2f40763543054be243acc1554a1b3d9cdf458aa0bd4ce86651b17
**Root cause digest:** sha256:7f2ffe8348267d11bc6c8e992d64ea416f5238512f9d8186ba4d4ed3b462119a

**Hypothesis:** Replace each hand-maintained enumeration with a stated criterion in the prose and a check that re-derives the list, so a skill added later or a case whose outcome changed breaks something instead of quietly contradicting the document.

**Root cause:** Three lists - the graph-touching skills, the `lineage/` modules and the open-case bullets - are maintained by hand in files that describe things which change every round, so each one drifts from what it describes and the drift is invisible to every gate.

**Files this workstream owns exclusively:** `references/lineage-v4.md`, `CLAUDE.md`,
`docs/pipeline-notes.md`, `tests/test_lineage_v4_routing_contract.py`, and any new test file
this workstream creates.

**Note on IMPL-14 and IMPL-15.** Both texts were already corrected in the working tree by the
v5 audit's own mandatory post-report update, which arrived as **unrecorded out-of-pipeline
movement**. Their cases are open and stay open: a correction delivered by movement is not work
(`### Out-of-pipeline code movement` in `references/lineage-v4.md`), and the same rule is why
IMPL-4 exists in workstream B. Verify the current text yourself, and put the attempt's weight
on the durable half — the re-derivation — not on retyping a sentence that already reads
correctly.

### IMPL-13: Derive `### Who runs this` from a criterion

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#13
**Case ID:** `case_65e5d1a4174a939a0f61f6b4`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** 💡 low
**Workstream:** G — Hand-maintained enumerations
**Model:** opus

#### Context

IMPL-16 of the previous round replaced a stale four-skill enumeration in the opening sentence
of `### Who runs this` with a category, so it could not drift again. One section down, the same
paragraph still enumerates: ten graph-touching skills, then six deliberately outside — **16 of
17**. `design-prototype` appears in neither list, having been added in 1.19.0 after the
paragraph was written. It is genuinely outside the graph (it builds a design artifact, records
no event, opens no case), so this is a documentation gap, not a routing one — the identical
drift the card was fixing, surviving one section below the fix.

#### What to do

1. Add `design-prototype` to the "Outside it by design" sentence with its reason.
2. Then do the durable half: make the two lists derivable. State the criterion for each side —
   a skill is graph-touching when it invokes the routing preflight and appends or admits graph
   events; it is outside when it writes no artifact the graph holds. Keep the enumerations, but
   make them checkable.
3. Update `tests/test_lineage_v4_routing_contract.py` accordingly. Note its own comment at
   `GRAPH_TOUCHING_SKILLS`: the tuple is *"named one by one on purpose"* because a glob would
   keep passing after a skill is renamed or dropped. **Keep that tuple explicit.** What the
   test should gain is the completeness check the prose cannot make: the two lists together
   account for **every** directory holding a `SKILL.md` — 10 + 7 = 17 — asserted as a partition
   with no overlap, so a skill added tomorrow fails until it is placed on one side.
4. Mutation-check: add a fake skill directory in a temp tree, confirm the partition test fails,
   remove it.

#### Scope

- Files: `references/lineage-v4.md` (`### Who runs this`),
  `tests/test_lineage_v4_routing_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] `design-prototype` appears in the "Outside it by design" sentence with its stated reason
- [ ] Both sides carry a written criterion, not just a list
- [ ] A test asserts the two lists partition every directory holding a `SKILL.md`: union equals
      the discovered set, intersection empty. The expected count is **derived from the
      filesystem**, not hard-coded
- [ ] The existing exact-string pins at `GRAPH_TOUCHING_SKILLS` and the "Outside it by design"
      sentence still pass, updated for the new wording
- [ ] Mutation probe performed and recorded
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- A skill that touches the graph only through `brain-memory`'s vault receipt is *not*
  graph-touching — `brain-memory` is already on the outside list with that reason
- `session-wrap-up` is the narrowest graph-touching skill and the paragraph explains why; that
  explanation must survive the rewrite
- The partition test must skip nothing: a new skill with no placement is exactly the failure
  this card is buying

#### Test scenarios

- **Unit:** union of the two lists equals `{d for d in repo if (d/"SKILL.md").exists()}`
- **Unit:** intersection is empty
- **Unit (mutation):** a temp skill directory with a `SKILL.md` and no placement → fails

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-14: Stop `CLAUDE.md` counting the `lineage/` modules by hand

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#14
**Case ID:** `case_7320c2b3179dc25f9c0526eb`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** 💡 low
**Workstream:** G — Hand-maintained enumerations
**Model:** opus

#### Context

The sentence introduced by IMPL-11 of the previous round read "`lineage/` is eight modules" and
then enumerated **ten**; the package holds **thirteen** `.py` files and `linter.py` — 64 lines,
the module behind every `lint` call in the contract — was named nowhere. A count contradicted
by its own list, in the file loaded into every session.

**The sentence has since been corrected in the working tree** by the audit's own post-report
update, which arrived as unrecorded movement rather than as work. Read `CLAUDE.md:191` and
confirm what it says now before changing anything. The case is open for the durable half.

#### What to do

1. Verify the current sentence: it should name the layering, list every module including
   `linter.py`, and either drop the count or state it consistently with what it lists.
2. Make it non-drifting. The layering claim is the part that carries information and was
   verified correct by walking every import; the count is the part that rots. Prefer stating
   the layering plus a derived count, or no count at all.
3. Add the check: a test asserting the module names enumerated in `CLAUDE.md` are exactly the
   `lineage/*.py` files on disk, entry points included or explicitly excluded by name. Put it
   in a new test file this workstream owns — do not add it to
   `tests/test_lineage_v4_routing_contract.py`, which is already 2,854 lines.
4. Mutation-check: add a scratch `lineage/` module in a temp tree, confirm the test fails,
   remove it.

#### Scope

- Files: `CLAUDE.md` (the `lineage/` layering bullet), new test file
- New files: one test file (e.g. `tests/test_claude_md_enumerations.py`)
- Dependencies: none

#### Definition of Done

- [ ] `CLAUDE.md` names every `lineage/*.py` module or states its exclusion criterion, and no
      count in that sentence contradicts its own list
- [ ] A test derives the module set from the filesystem and compares it with what `CLAUDE.md`
      enumerates; the expected set is **not** hard-coded
- [ ] Mutation probe performed and recorded
- [ ] `CLAUDE.md` stays within its cap after the edit (`wc -c`); if it does not fit, the
      overflow goes to `docs/pipeline-notes.md` using the existing mechanism
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- `__init__.py` and `__main__.py` are package entry points, not modules in the layering sense —
  the test must take a side and the prose must match it
- A module added later with no mention in `CLAUDE.md` is exactly the failure this buys
- The test reads a project-specific file; keep it clearly separated from the toolkit contract
  tests so it does not read as a portable rule

#### Test scenarios

- **Unit:** enumerated set equals `{p.stem for p in Path("lineage").glob("*.py")}` minus the
  stated exclusions
- **Unit (mutation):** add `lineage/scratch.py` in a temp tree → fails
- **Unit:** `wc -c CLAUDE.md` under the cap

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-15: Re-derive the Known Issues sections from the graph

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#15
**Case ID:** `case_455dd908d327f9933de929f4`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** 💡 low
**Workstream:** G — Hand-maintained enumerations
**Model:** opus

#### Context

The bullet "The provenance boundary exists only at the CLI layer" sat under a heading asserting
that *no review has observed these, so nothing can plan them*. It **is** a graph case —
`case_8b8803ac6f63ef2cfee25bde`, open, first observed by `artifact_v3_verify_report_20260727` /
`run_v3_verification_20260727`, and now being planned as IMPL-3 in this very guide. The
heading's whole purpose is to tell a planner what cannot be planned, so a plannable case filed
under it is the one error that section cannot afford. It was present at v4 and not caught then.

**The bullet has since been moved** by the audit's post-report update, again as unrecorded
movement. The audit's own recommendation names the durable half: *"this run found one misfile
out of twelve bullets, which is a rate, not an incident"* — so re-derive the section rather
than fixing the one bullet.

#### What to do

1. Re-derive **both** sections against the graph, not by reading. For every case ID named under
   *Open cases on the graph*, run
   `python3 references/lineage-v4.py project-cases --root . --case-id {case_id}` and confirm the
   outcome is `open`. For every item under *Not graph cases*, confirm no case exists for it —
   the honest check is to list all case IDs on the graph and show the item matches none.
2. Fix whatever the pass finds, and report the count checked and the count moved.
3. Write the derivation down as a step, so the next round runs it instead of re-reading. The
   natural home is the Known Issues preamble in `CLAUDE.md`, which already carries the
   `project-cases` command and the sentence *"Case IDs are authority; read outcomes and attempt
   history from the graph, never from this file"* — extend that to say the section itself is
   re-derived, and name the command that does it.
4. Do **not** add a test that reads `.review-lineage/` and asserts current outcomes. The ledger
   changes every round, so such a test would fail on every legitimate append; this check belongs
   to the post-report procedure, not to the suite. Say that where you write the step down, so
   the next agent does not add it.

#### Scope

- Files: `CLAUDE.md` (Known Issues preamble and both sections)
- New files: none
- Dependencies: none
- Note: the procedural half touches only `CLAUDE.md`. If you conclude the step belongs in
  `references/post-report-apply.md` instead, **stop** — workstream D owns that file this round;
  surface it rather than editing it.

#### Definition of Done

- [ ] Every case ID under *Open cases on the graph* verified `open` via `project-cases`, and
      the count is reported
- [ ] Every item under *Not graph cases* verified to have no case, and the count is reported
- [ ] Any misfiled item is moved with its case ID
- [ ] The re-derivation is written down as a named step with its exact command
- [ ] The reason no test performs this check is written down beside it
- [ ] `CLAUDE.md` stays within its cap (`wc -c`); overflow goes to `docs/pipeline-notes.md`
- [ ] `python3 -m unittest discover -s tests -t .` passes

#### Edge cases

- A case that is `verified_resolved` must not appear under *Open cases* — the same pass catches
  that direction too
- `project-cases` answers `ambiguous` and returns no rows on a divergent frontier; if that
  happens, the derivation is blocked and must say so rather than falling back to reading
- An unknown case ID answers `unavailable` rather than being silently absent — treat that as a
  finding, not as a pass

#### Test scenarios

- **Integration:** run `project-cases` for every ID named in `CLAUDE.md` → all resolve, all
  `open`
- **Integration:** the full case list from the graph → no `open` case is missing from the
  section
- **Unit:** `wc -c CLAUDE.md` under the cap

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream H — The truncated dump artifact

**Attempt:** attempt_v5_h_dump_artifact
**Hypothesis ID:** hyp_ce9145339aca3644 — sha256:ce9145339aca364446845981b7fd22d7d7f6ed8b16ae9a2733577b1f72c11053
**Root cause digest:** sha256:56ac3db43f18a207c4e0d1fb5dbda8036a05994bc7a9190ca0981de353b7cf57

**Hypothesis:** Write the frame dump to a temporary path and rename it on success, so a killed child leaves no file at all and a failed re-run cannot destroy a previously good dump.

**Root cause:** The render timeout bounds the child process but not its output file, so a partial `job.out` from a killed child is indistinguishable to the reader from a complete one.

**Files this workstream owns exclusively:** `design-prototype/tools/dump-frames.js`,
`design-prototype/tools/generate-fig.js`.

### IMPL-16: Quarantine a timed-out frame dump

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#16
**Case ID:** `case_544360841d535bf5075f8e5f`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** 💡 low
**Workstream:** H — The truncated dump artifact
**Model:** sonnet

#### Context

`design-prototype/tools/dump-frames.js:51-71` bounds the child render at 90 s, kills it, clears
the timer first and checks `timedOut` before the exit code — all correct, and all landed by
IMPL-4 of the previous round. What the bound cannot do is stop the killed child leaving a
**truncated `job.out`** on disk, which a later `generate-fig.js` reads as good. The
implementation reported this itself rather than papering over it.

Deleting the partial file is **not** the fix: a re-run that times out would then destroy a
previously good dump.

#### What to do

1. Have the child write to a temporary path in the same directory, and rename to the final
   `job.out` only after a clean, non-timed-out exit. A same-directory rename is atomic on the
   platforms this tool targets; a rename across filesystems is not, so keep the temp file
   beside the target.
2. On timeout or a non-zero exit, remove the temporary file and leave any existing `job.out`
   untouched.
3. Check whether `generate-fig.js` needs a matching change — if it globs the output directory,
   the temp name must not be picked up.

#### Scope

- Files: `design-prototype/tools/dump-frames.js`, `design-prototype/tools/generate-fig.js`
- New files: none
- Dependencies: none — Node ≥ 22, already declared in `design-prototype/tools/package.json`

#### Definition of Done

- [ ] A timed-out or failed render leaves **no** new `job.out`, and any pre-existing `job.out`
      is byte-identical to what it was before the run
- [ ] A successful render produces `job.out` with the same content it produces today
- [ ] The temporary file is removed on every failure path, including an exception
- [ ] `generate-fig.js` cannot read the temporary file — demonstrated, not assumed
- [ ] The timeout behaviour from the previous round is unchanged: timer cleared first,
      `timedOut` checked before the exit code, 90 s justified and overridable two ways

#### Edge cases

- The tool's dependencies (`kiwi-schema`, `pako`, `puppeteer-core`) install in the target
  prototype, not in this repository — verify by reading and by a scripted dry run rather than
  by running the full `.fig` export, and say which you did
- A crash between rename and the next read is fine; a crash between write and rename must leave
  the old file
- Two concurrent runs in one directory must not rename each other's temp file — include the pid
  or a random suffix in the temp name

#### Test scenarios

- **Unit:** simulate a timeout → temp file gone, `job.out` absent or unchanged
- **Unit:** simulate a non-zero exit → same
- **Integration:** successful run → `job.out` present with expected content; re-run that times
  out → the good file survives

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream I — Function length (round 2)

**Attempt:** attempt_v5_i_function_length
**Hypothesis ID:** hyp_99e7ecf93b4b1d87 — sha256:99e7ecf93b4b1d87c024835cbec531931171a74d607593f2ced41964278ed185
**Root cause digest:** sha256:bbefdc72522e0e108a433334da5071637f5c85e77a23835e46f5f2226c302d6e

**Hypothesis:** Split each function past the length threshold at a named seam or record an explicit, justified decision that it stays whole, binding every measurement the finding named rather than the one that was easiest to move.

**Root cause:** The previous round's DoD bound only the file-size half of a finding that named file size and function length, so the length measurement closed by omission and the longest function grew during the round that closed its case.

**Files this workstream owns exclusively (round 2):** `lineage/ingress.py`, `lineage/cli.py`,
`lineage/projection_handlers.py`.

### IMPL-7: Bind the function-length half of the size finding

**Source:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`#7
**Case ID:** `case_a3cdecf0dc328dfdf46bfea2`
**Source artifact:** `art_code_review_v5_20260728` at `sha256:756ac186258d3198f82e1f10daef7e43ae477acc815992f0c986a2c53d712a4a`
**Severity/Priority:** ⚠️ medium
**Workstream:** I — Function length (round 2)
**Model:** opus

#### Context

v4 finding 11 named file size **and** function length and listed `ingress.py`. IMPL-11's DoD
bound only `model.py`'s size and `cli.main`. `case_a9d349f30749ddcfe980bf98` is
`verified_resolved` on the file-size half, which was decisively met (2,774 → 1,410 lines). Four
functions of ≥150 lines remain: `ingest_review` **220**, `cli.parser` **191**,
`_apply_artifact` **160**, `_apply_verification` **156**. `ingest_review` is now the package's
longest, up from the 217 the guide measured — it grew during the round that closed its case.
Only `cli.parser` carries a written justification for staying whole.

This is the finding behind the convention in `CLAUDE.md`: *when a finding names several
measurements, the DoD binds each or says which are out of scope.* This card's DoD therefore
names all four.

#### What to do

1. `ingest_review` — split at the seam the report names: the preflight/validation block versus
   the event-construction block. **IMPL-1 restructures this function's bootstrap path**, so
   start from its result, not from the pre-round text.
2. `cli.parser` — it already carries a written justification. Confirm the justification is still
   accurate after IMPL-1 and record the decision explicitly; do not split it just to move a
   number.
3. `_apply_artifact` — it is one long validation cascade with per-artifact-type branches; the
   obvious seam is one helper per artifact type. Note that the bare `validate_document_ref`
   inside it must stay on the projection path (see IMPL-2) — a split must not turn it into a
   binding call.
4. `_apply_verification` — same treatment; find a seam or record the decision.
5. Whichever functions stay whole, record the decision where a reader will find it — a
   docstring line, not a commit message.

#### Scope

- Files: `lineage/ingress.py`, `lineage/cli.py`, `lineage/projection_handlers.py`
- New files: only if a seam genuinely wants one; the package's layering rule is that a module
  imports only downwards (`schema` → `projection_handlers` → `model`), and a new file must not
  break it
- Dependencies: none

#### Definition of Done

- [ ] Each of the four named functions is **either** under the threshold **or** carries a
      written justification for staying whole — all four accounted for, none left silent
- [ ] `ingest_review` is measurably shorter than 220 lines, and the figure is reported
- [ ] Behaviour is unchanged, proved the way IMPL-11 proved its refactor pure: run `lint`,
      `project-cases` and `resolve` against this repository's `.review-lineage/` before and
      after, and diff the JSON — **byte-identical**
- [ ] `python3 -m unittest discover -s tests -t .` passes with no test edited to accommodate a
      rename; `ruff` and `mypy` clean
- [ ] No module imports upward after the change — demonstrate by walking every `from .` import

#### Edge cases

- Splitting `_apply_*` handlers must keep them mixed into `Graph` the way
  `projection_handlers.py` does today, or projection breaks silently
- A helper extracted from `ingest_review` must stay inside the atomic path — the ingress is
  atomic by contract, and a helper that appends independently would break that
- Renaming a public function breaks `lineage/__init__.py` `__all__` and possibly the exact-string
  tests; prefer private helpers

#### Test scenarios

- **Unit:** existing ingress, CLI and projection tests pass unchanged
- **Integration:** byte-identical CLI JSON before and after, for `lint`, `project-cases` and
  `resolve`
- **Integration:** a full bootstrap → plan → attempt → verify run on a fixture ledger

#### Dependencies

- Blocked by: IMPL-1 (shares `lineage/ingress.py` and restructures `ingest_review`)
- Blocks: nothing

---

## Execution plan

### Round 1 (parallel)

- **Agent 1 — Workstream A: Write-path trust checks in the ledger writer** — IMPL-1, IMPL-2, IMPL-3, IMPL-5 — files: `lineage/model.py`, `lineage/ingress.py`, `lineage/__init__.py`, `tests/test_lineage_v4_bootstrap.py`, `tests/test_lineage_v4_hardening.py` — complexity: L — model: opus
- **Agent 2 — Workstream B: The snapshot exclusion narrowing guard** — IMPL-4 — files: `lineage/snapshot.py`, `tests/test_lineage_v4_validation.py` — complexity: S — model: sonnet
- **Agent 3 — Workstream C: Absence tests for the shared-reference mechanism** — IMPL-6, IMPL-12 — files: `install.sh`, `tests/test_shared_reference_integrity.py` — complexity: M — model: sonnet
- **Agent 4 — Workstream D: Context byte budgets** — IMPL-8, IMPL-10 — files: `references/claude-md-template.md`, `references/post-report-apply.md`, `conversion-review/SKILL.md`, `legal-review/SKILL.md`, `ux-review/SKILL.md`, new `references/*.md` — complexity: XL — model: opus
- **Agent 5 — Workstream E: Gating the tier-2 numbers** — IMPL-9 — files: `pyproject.toml`, `.github/workflows/tests.yml` — complexity: S — model: sonnet
- **Agent 6 — Workstream F: The regression verdict's missing sink** — IMPL-11 — files: `merge-reviews/SKILL.md`, `tests/test_lineage_v4_merge.py` — complexity: S — model: sonnet
- **Agent 7 — Workstream G: Hand-maintained enumerations** — IMPL-13, IMPL-14, IMPL-15 — files: `references/lineage-v4.md`, `CLAUDE.md`, `docs/pipeline-notes.md`, `tests/test_lineage_v4_routing_contract.py`, new `tests/test_claude_md_enumerations.py` — complexity: M — model: opus
- **Agent 8 — Workstream H: The truncated dump artifact** — IMPL-16 — files: `design-prototype/tools/*.js` — complexity: S — model: sonnet

### Round 2 (after Round 1)

- **Agent 9 — Workstream I: Function length** — IMPL-7 — requires: Workstream A — files: `lineage/ingress.py`, `lineage/cli.py`, `lineage/projection_handlers.py` — complexity: L — model: opus

### Round 3 (sequential) — Integration

- Verify all changes together: full suite, `ruff`, `mypy`, branch coverage against the new
  floor, `./install.sh`, and `python3 references/lineage-v4.py lint --root .`. Resolve
  conflicts, then record the round integrations.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 8 parallel | 15 | XL | opus, sonnet | none |
| 2     | 1 | 1 | L | opus | Round 1 (Workstream A) |
| 3     | 1 sequential | integration | M | opus | Round 2 |

### File ownership map — no two round-1 workstreams share a file

| Workstream | Owns |
|---|---|
| A | `lineage/model.py`, `lineage/ingress.py`, `lineage/__init__.py`, `lineage/legacy_bootstrap.py` (call sites), `tests/test_lineage_v4_bootstrap.py`, `tests/test_lineage_v4_hardening.py` |
| B | `lineage/snapshot.py`, `tests/test_lineage_v4_validation.py` |
| C | `install.sh`, `tests/test_shared_reference_integrity.py` |
| D | `references/claude-md-template.md`, `references/post-report-apply.md`, `conversion-review/SKILL.md`, `legal-review/SKILL.md`, `ux-review/SKILL.md`, new `references/*.md` |
| E | `pyproject.toml`, `.github/workflows/tests.yml` |
| F | `merge-reviews/SKILL.md`, `tests/test_lineage_v4_merge.py` |
| G | `references/lineage-v4.md`, `CLAUDE.md`, `docs/pipeline-notes.md`, `tests/test_lineage_v4_routing_contract.py`, new `tests/test_claude_md_enumerations.py` |
| H | `design-prototype/tools/dump-frames.js`, `design-prototype/tools/generate-fig.js` |
| I (round 2) | `lineage/ingress.py`, `lineage/cli.py`, `lineage/projection_handlers.py` |

`lineage/cli.py` is touched by A only as a call-site rename under IMPL-3; if that turns out to
be more than a rename, it is a round-2 concern and belongs to I. Say so rather than widening A.

---

## Handoff — observations this planning run made about the pipeline

A `guide` cannot open a case (`ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide`), so these are not cards
and this guide is not their source. They go to a **scoped review of the pipeline surface this
planning run exercised** — the `impl-guide` routing preflight, ref-set selection for a planning
run, and guide registration — which is the review the routing preflight already authorizes
(`## Routing preflight`, the row that runs a review scoped to what the invocation touches). Its
ingest opens the cases; a later `/impl-guide` plans on them.

**Reproduce these rows verbatim in that review's findings table.** Nothing else carries them:
`### Partial-bootstrap ingress` reads the findings table and only the findings table, and the
fingerprint covers `type`, `severity`, `location` and `problem`, so a reworded cell opens a new
case beside the one it meant to continue.

| Type | Severity | Location | Problem | Recommendation |
|---|---|---|---|---|
| Rule discovered from code | ⚠️ medium | `lineage/resolver.py` `_carried_forward_ref_gate`, `impl-guide/SKILL.md` `## Lineage preflight` | `impl-guide`'s preflight cannot detect out-of-pipeline code movement. Only `source_ref_set` is gated, and it deliberately relaxes to carry-forward, so the resolver returns `complete` with zero warnings while the working tree has moved past `current_refs`. The routing table's movement row is triggered by `STALE_CODE_HEAD`, which this flow therefore never sees. Measured this run: `current_refs` = `sha256:756ac186…`, verified working tree = `sha256:01e1f816…`; the movement was found only because the planning run took a snapshot by hand, which the skill does not instruct for a continuation. | Either have `impl-guide` verify a snapshot against `current_refs` as part of its preflight and route the difference, or state in `## Routing preflight` that the movement row is unreachable for planning flows and that `/start-impl` is where it surfaces. |
| Invented convention | ⚠️ medium | `impl-guide/SKILL.md` step 7.5, `references/lineage-v4.md` `### Artifact finalization order` | Neither document says which ref set a planning run and its guide artifact carry when the tree has moved since the source review: the source artifact's audited ref, or the current head. This run chose the source review's audited ref set, matching the v4 round's precedent, with nothing stating it. Two guides at the same frontier can therefore carry different ref sets, and after `case_fc74fd0276d61a22b0baf5e2` is fixed the choice also decides whether the guide's own `document_ref` binds. | State the rule in `### Artifact finalization order`: a planning run and its guide carry the ref set of the code the plan is *about*, and the guide's `document_ref` revision must equal that ref set's head. |
| Invented convention | 💡 low | `impl-guide/SKILL.md` `### Step 4: Group into workstreams`, `start-impl/SKILL.md` exclusive file ownership | The workstream rule is stated as "same file = same workstream", but nothing says how a **shared existing test file** is allocated when two otherwise independent workstreams both need it. This run allocated `tests/test_lineage_v4_routing_contract.py` and `tests/test_lineage_v4_validation.py` by fiat and wrote the ownership into the cards. `start-impl`'s exclusive-file-ownership rule assumes the guide already resolved this. | Say in step 4 that the guide emits an explicit file-ownership map covering test files, and that a card needing a file another workstream owns states a blocker rather than editing it. |
| Rule discovered from code | 💡 low | `lineage/model.py` `register_finalized_artifact` | This planning run exercises `case_fc74fd0276d61a22b0baf5e2` while planning its fix: the guide is registered with a `document_ref` whose revision is the source review's audited ref, in a tree that has already moved past it, and the writer accepts it because it never validates the locator revision. The defect is not hypothetical for the pipeline's own artifacts — every guide, report and receipt in this repository entered the same way. | Note in the card (IMPL-2) that the repository's existing artifacts were registered under the unbound writer, and that a post-fix `lint` over the historical ledger is the check that the fix is write-time only. Already carried into IMPL-2's edge cases. |

**Refusals this run reasoned about:** none. `verify-snapshot`, `resolve` and `lint` each
returned `complete` on the first call, with zero warnings. That is worth recording as the
absence it is, rather than leaving a reader to assume the section was skipped.
