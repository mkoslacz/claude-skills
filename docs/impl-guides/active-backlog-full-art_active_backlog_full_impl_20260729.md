# Implementation Report — active backlog from both code-review entry points

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_active_backlog_full_plan_20260729` at
  `sha256:8b90c4fa3d7759c4676549a162ed90ec75cc9642b3a053e6e3653335fec2c2b8`;
  all three capability cases remain open pending `/impl-verify`:
  `case_2d8d176d1d8b3f2253b846f2`,
  `case_3136de5fc22591bc1141f5d4`, and
  `case_655c5cff5b9e3031f34143bf`.
- **Source proposal:** `art_active_backlog_proposal_20260729` at
  `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`.
- **Guide source ref:** `repo_claude_skills` / `toolkit` at
  `sha256:5fa57cd7c95d55d0ddb1b8c3f2e758e4a4724b21984932dfd2254e777a58c930`.
  The three explicit `manual_hotfix` integrations carry that immutable guide
  forward; it was not re-registered after code movement.
- **Graph frontier:** `evt_active_backlog_full_round3_integration_20260729`
  (`sha256:ac532c6a0422b6a963d7bf22fcc26695642bcbf70115635e6d9c3358098a52ac`).
- **Current code ref:** `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8`.
- **Evidence/release boundary:** implemented and integrated locally; annotated
  `v1.30.0`; not pushed, deployed, live-verified, or case-closed.

### Attempts and integrations

| Card | Attempt | Case | Approach digest | Result ref | Integration proof |
|---|---|---|---|---|---|
| IMPL-1 | `attempt_active_backlog_full_a_review_projection` | `case_2d8d176d1d8b3f2253b846f2` | `sha256:ddc5cc1b20bb53fbdfad81ba4c4022f2f1a0266bea7d1e0fdba91c2ef207f5ad` | `sha256:74e0c08015098e58af529f90b65a489fb6ba7be2f832daf90fde327a16a1ab96` | `evt_active_backlog_full_round1_integration_20260729`; `art_active_backlog_full_round1_integration_20260729` / `sha256:f6d9f8cf6da60090f4e7778c72453b1f1ce890baab3ab518c9fea352b9460462` |
| IMPL-2 | `attempt_active_backlog_full_b_plan_set` | `case_3136de5fc22591bc1141f5d4` | `sha256:8d526581f1045a5cb9af3a88d126dca3115454f8b94253c92abfe5302646564f` | `sha256:a2a419b0e724f6372538e63bfd19df22fc6d4e448cc776e950b64b75d9594b8b` | `evt_active_backlog_full_round2_integration_20260729`; `art_active_backlog_full_round2_integration_20260729` / `sha256:3530c580a271501e9d751bf4194205c6867176eb115c85127c1e4df0be5475b9` |
| IMPL-3 | `attempt_active_backlog_full_c_contracts` | `case_655c5cff5b9e3031f34143bf` | `sha256:a5126987cdccbf8c7f9f1ed656f5519853a192e03fae19524e7d01ee494dd75b` | `sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8` | `evt_active_backlog_full_round3_integration_20260729`; `art_active_backlog_full_round3_integration_20260729` / `sha256:29d663ca55177b691b4f5cba422bd2a702c508450e130ccd0b45091743f4d359` |

All three attempts are `implemented` with `unverified` evidence and retain the
guide's capability-specific `approach_digest`. Their recorded route-change
clause is `ROUTE CHANGE from the recorded hypothesis: none.`

## Semantic retrieval

- **Semantic summary:** A full or redo code review can now optionally emit the
  same detached, total active-planning companion. `/impl-guide --active-backlog`
  revalidates either producer's companion, partitions only new local work by
  its original source receipt, and records the remaining routes as executable
  handoffs rather than merging provenance.
- **Delivery state:** implemented, integrated and locally tagged; unverified.
- **Retrieval terms:** active backlog; extended code review; redo code review;
  detached companion; source-bound guide; verification handoff; coverage index.

## Results

| IMPL | Status | Delivered |
|---|---|---|
| IMPL-1 | ✅ | Read-only `active-planning-set` API and CLI; normative reference; explicit opt-in sidecar procedure for both `extended-code-review` and `redo-code-review`; no lifecycle writer was added. |
| IMPL-2 | ✅ | Exclusive `/impl-guide --active-backlog <companion>` route accepts both producer literals, re-derives and lints the sidecar, validates every partition before the first writer, and leaves a resumable non-authoritative coverage index with concrete existing-guide, verification, target-review, and owner-carry handoffs. |
| IMPL-3 | ✅ | Real 22-case regression fixture (6 new / 16 historical), two-source partition refusal, sealed-byte read purity, both-review scoped contracts, public API and profile-harness coverage, release metadata, `v1.30.0`, and the repaired profile fixture request. |

## System boundary

- The companion is neither a registered artifact nor a guide source. It cannot
  open, close, verify, or otherwise change a case.
- Default full review, redo review, and ordinary source-only impl-guide remain
  unchanged. The new route is explicit and mutually exclusive.
- The profile harness now constructs a real `review_ingested` companion and a
  full, current verification-handoff request. This fixed an actual stale
  fixture contract rather than masking it in the test.
- All integration records use `manual_hotfix` because the work was applied on
  the active branch rather than imported from a worktree. They are graph
  carry-forward records, not verification claims.

## Quality gates

| Gate | Result |
|---|---|
| Focused active-planning, planner, review-contract, profile, and CLAUDE tests | 72 passed |
| `python3 -m unittest discover -s tests -t .` | 759 passed |
| `python3 -m ruff check . --cache-dir /tmp/claude-skills-ruff-cache` | passed |
| `python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache` | passed; 17 source files |
| `COVERAGE_FILE=/tmp/claude-skills-coverage python3 -m coverage run -m unittest discover -s tests -t . && COVERAGE_FILE=/tmp/claude-skills-coverage python3 -m coverage report` | 759 passed; 78.3% total |
| Main-tree `tests.test_shared_reference_integrity.SymlinkIntegrityTests` | 1 passed |
| `python3 references/lineage-v4.py lint --root .` before report registration | complete; 526 events, 136 cases, 79 attempts; only historical unadmitted-findings warning |

All cache-writing gates used the redirected cache locations shown above. The
skill installer was rerun successfully after the instructions changed.

## Deviations from plan

None. The operator's explicit scope clarification was implemented as a shared
contract for both full and redo code review, not as a redo-only compatibility
shim.

## Failed / skipped cards

None.

## Findings

No new standalone finding was observed. The stale profile-fixture request found
while exercising IMPL-3 was repaired in this round and is covered by the public
profile operation test; it is not an unresolved follow-up.

## Follow-up

Run `/impl-verify` for this exact guide in a fresh session. It alone may record
`verified_delivered` for the three capability cases; do not re-register the
guide or manually close a case.
