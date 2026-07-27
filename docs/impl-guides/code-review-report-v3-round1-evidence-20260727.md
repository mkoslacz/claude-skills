# Round 1 Evidence — artifact_v3_plan_20260727

Immutable evidence record for the four Round 1 attempts. Its `sha256` is the
`evidence_digest` carried by each `attempt_progressed` event.

**Evidence state: `unverified`.** This records that the work was implemented and
that the suite passes at this head. It is not verification: no case was observed
against a verification artifact, and no case outcome changed. `/impl-verify` is
the only gate that can turn any of this into `verified_resolved`.

## Refs

| Axis | Value |
|------|-------|
| Attempt base head (all four) | `sha256:21604f700f53cfb34c2de5490f4cedf2005c304681c33b747c8f3ad3fc8b9126` |
| Result head (verified snapshot) | `sha256:12aade7a71be64b93d976eeb85950d5512c39a906e26a3c64611eccc113a3439` |
| Snapshot scope | `repo_claude_skills` / `toolkit` |
| Snapshot exclusions (effective) | `.git`, `.review-lineage`, `__pycache__`, `docs/audits`, `docs/impl-guides` |
| Files in snapshot | 128 |
| Graph frontier before integration | `evt_attempt_wsd_20260727` |

The effective exclusion list gained `__pycache__` mid-round because IMPL-9
landed: caller exclusions are now unioned with the defaults instead of replacing
them, and `__pycache__` joined the defaults. The base and result digests
therefore rest on different exclusion bases and are **not** a byte-comparable
pair. That is a consequence of the change under implementation, not drift.

## Commands and outcomes at the result head

```text
python3 -m unittest discover -s tests -t .
  Ran 101 tests — OK          (baseline before Round 1: 68)

python3 references/lineage-v4.py lint --root .
  complete — 18 events, 6 artifacts, 6 runs, 13 cases, 22 observations,
  4 attempts, 0 errors, 0 warnings

./install.sh
  exit 0 — 16 skills linked, 32 links across 2 agents

python3 references/lineage-v4.py snapshot  --root . --repo-id repo_claude_skills \
  --repo-key github.com/mkoslacz/claude-skills --component toolkit \
  --exclude docs/audits --exclude docs/impl-guides --output round1-snapshot.json
  complete — sha256:12aade7a…

python3 references/lineage-v4.py verify-snapshot --root . --manifest round1-snapshot.json
  complete
```

Symlink health checked separately (`[ -L {skill}/references ]` across all 16
skill directories, the check `git status` cannot make): all 16 resolve.

## Per-attempt result

| Attempt | Cards | Work state | Cases | New tests |
|---|---|---|---|---|
| `attempt_v3_wsa_20260727` | IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5 | `implemented` | 5 | 13 |
| `attempt_v3_wsb_20260727` | IMPL-6, IMPL-7, IMPL-8 | `implemented` | 3 | 10 |
| `attempt_v3_wsc_20260727` | IMPL-9 | `implemented` | 1 | 3 |
| `attempt_v3_wsd_20260727` | IMPL-10 | `implemented` | 1 | 7 |

All four attempts share this one evidence digest because one suite run at one
head is what verified them; splitting it into four identical digests would
assert four independent measurements that were never made.

## Deviations recorded against DoD

Two, both declared by their implementing agent rather than discovered afterwards:

1. **IMPL-6** — the card and the source report locate the refusal in
   `append_event` (`lineage/model.py:2123-2124`). It was implemented one layer
   out, in `append_lifecycle_event`, which the CLI `append` routes to. Reason
   given: refusing inside `append_event` breaks roughly 60 of the 68 baseline
   tests across five files that workstream did not own, because
   `tests/lineage_test_support.py` constructs `repository_registered`,
   `artifact_registered` and `integration_recorded` through it. The refusal
   therefore covers the operator-facing surface the v3 finding's own
   demonstrated exploit used, and not the in-process writer. Whether that
   satisfies the finding is `/impl-verify`'s call.
2. **IMPL-1** — the card's second step asks for "a single locked/transactional
   admission path". Achieved as a CAS property (an interleaved event cannot
   produce a successful write, proven by two race tests) rather than as one
   lock. Reason given: `init_ledger` and `_append_event` each take `flock` on
   their own descriptors, and a second `flock(LOCK_EX)` on the same path in the
   same process blocks forever — an outer lock would self-deadlock. A true
   one-lock transaction needs a locked `init_ledger`+append variant inside
   `lineage/model.py`, another workstream's file.

## Cross-workstream repairs applied by the orchestrator

- `impl-verify/SKILL.md` — cherry-pick conflict between Workstream D's inserted
  finalization-order block and the 1.14.0 step renumbering (`7/8` → `8/9`,
  `**Normal V4 only:**` → `**Normal graph flow only:**`). Both sides kept.
- `tests/test_lineage_v4_merge.py`, `tests/test_lineage_v4_e2e.py` — one
  `source_file` line each. IMPL-5 makes that receipt field mandatory; both files
  exercise the merge call contract and belonged to no workstream this round.

## Boundary

- Not merged to any upstream, not pushed, not deployed, not live-verified.
- Evidence state `unverified` on all four attempts.
- No case outcome changed. No case is claimed fixed.
