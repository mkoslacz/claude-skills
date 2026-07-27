# Round 2 and 3 Evidence — artifact_v3_plan_20260727

Immutable evidence record for attempts `attempt_v3_wse_20260727`,
`attempt_v3_wsf_20260727` and `attempt_v3_wsg_20260727`. Its `sha256` is the
`evidence_digest` carried by each of their `attempt_progressed` events.

**Evidence state: `unverified`.** The work is implemented and the suite passes at
this head. It is not verification: no case was observed against a verification
artifact and no case outcome changed. `/impl-verify` is the only gate that can
turn any of this into `verified_resolved`.

## Refs

| Axis | Value |
|------|-------|
| Attempt base head (all three) | `sha256:12aade7a71be64b93d976eeb85950d5512c39a906e26a3c64611eccc113a3439` |
| Result head (verified snapshot) | `sha256:0178023d0e031ca98cec2a067054bc583efac5be06899ae4e4b89499cd1b2e58` |
| Snapshot scope | `repo_claude_skills` / `toolkit` |
| Effective exclusions | `.git`, `.review-lineage`, `__pycache__`, `docs/audits`, `docs/impl-guides` |
| Files in snapshot | 134 |
| Graph frontier before integration | `evt_attempt_wsg_20260727` |

## Commands and outcomes at the result head

```text
python3 -m unittest discover -s tests -t .
  Ran 143 tests — OK          (Round 1 result: 101; original baseline: 68)

./install.sh
  exit 0 — 16 skills linked, 32 links across 2 agents

symlink health: [ -L {skill}/references ] across all 16 skill directories — 16/16
  (the check `git status` cannot make; `core.symlinks=false` is set in this repo)

python3 references/lineage-v4.py lint --root .
  complete — 28 events, 7 artifacts, 7 runs, 13 cases, 22 observations,
  7 attempts, 0 errors, 0 warnings

python3 references/lineage-v4.py snapshot ... --exclude docs/audits --exclude docs/impl-guides
  complete — sha256:0178023d…, 134 files
python3 references/lineage-v4.py verify-snapshot --root . --manifest final-snapshot.json
  complete

python3 -c "import lineage; ..."
  32 exports; project_cases callable
```

## Per-attempt result

| Attempt | Scope | Work state | Cases | New tests |
|---|---|---|---|---|
| `attempt_v3_wse_20260727` | IMPL-11 — `project-cases` | `implemented` | 1 | 17 |
| `attempt_v3_wsf_20260727` | IMPL-12, IMPL-13 — routing and movement contract tests | `implemented` | 2 | 25 |
| `attempt_v3_wsg_20260727` | deferred cross-file DoD of IMPL-3, 4, 5, 6, 7, 9, 11 | `implemented` | 7 | 0 (1 assertion corrected) |

Three attempts share one evidence digest because one suite run at one head is
what verified them.

## Why Workstream G exists

Round 1 and Round 2 were parallelized by exclusive file ownership, which is what
kept six agents from colliding. The cost is that every card whose behaviour is
*documented* in a file another workstream owned could only report the required
text. `references/lineage-v4.md` alone was named by four cards across the two
rounds.

Those deferrals could not be recorded against the attempts that raised them:
attempts A–D were already `implemented` and integrated, and `implemented` has no
onward transition (`lineage/model.py`, `allowed_transitions`). Attempt G is
therefore a real attempt with its own hypothesis over the seven cases whose DoD
the ownership fence deferred — not a bookkeeping entry, and not a movement
record, which must never stand in for work.

## Contract collision resolved in this round

`tests/test_lineage_v4_routing_contract.py` (IMPL-12) pinned the movement
procedure's step-3 sentence verbatim. The same round's IMPL-6 rewrote that step:
`integration_recorded` no longer goes through the generic `append`. The test
failed, correctly, and the assertion was updated to the sentence the code makes
true. The guide anticipated this shape and told IMPL-12 to assert routing lines
rather than neighbouring text; it landed on the movement procedure anyway,
because that section is both routing contract and changed behaviour.

The direction of the fix is not negotiable: prose that instructs a command the
writer refuses is wrong, whatever pinned it.

## Deviations recorded against DoD

Beyond the two carried from Round 1 (IMPL-6's refusal layer, IMPL-1's CAS
property in place of one lock), one partial remains:

- **IMPL-4** — "one parser, used by every `document_ref` validation site" holds
  for the two ingress sites. `lineage/model.py:509` and
  `lineage/legacy_bootstrap.py` still call the bare syntax check.
  `lineage/locator.py` exists so they have somewhere to migrate to; the
  migration is a `model.py` change and was not in this round's scope.

## Boundary

- Not merged to any upstream, not pushed, not deployed, not live-verified.
- All three attempts: `work_state` `implemented`, `evidence_state` `unverified`.
- No case outcome changed. No case is claimed fixed.
