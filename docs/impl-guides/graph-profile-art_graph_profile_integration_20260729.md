# Integration Receipt — Lineage graph profiling

- **Date:** 2026-07-29
- **Guide:** `art_graph_profile_plan_20260729`
- **Attempt:** `attempt_gp_a_lineage_profile`
- **Integration run / artifact:** `run_graph_profile_integration_20260729` / `art_graph_profile_integration_20260729`

## Movement

- **Operation:** `cherry_pick`
- **Expected ref:** `repo_claude_skills` / `toolkit` → `sha256:f6d131e398bd870ab16dfe5ebb5c7c9f7da7a393b2daeeb94e6acfe261ea3763`
- **Result ref:** `repo_claude_skills` / `toolkit` → `sha256:e580f5418e4c5ab58cc47cfb72aa6805321790f300698d7aa38cd6ede6561280`
- **Integrated commits:** `a35ad9427531ca6843e7fe25508d9900b55a4de8` (`feat(lineage): add disposable profiling harness`), `75621a24a59871c5a3fa64551b4b14fe72353195` (`feat(lineage): scale profile linear history`)
- **Pre-integration postflight:** `resolve(start-impl, mode=resume)` was `complete` at `evt_gp_a_attempt_progressed_20260729` / `sha256:8c45a6623199dd5b331b0eac8f053371a8787b0c41505cf29754b4381899e267`.

## Evidence bound to this receipt

The explicit launcher was run from `/tmp`, never against a live writer root:

```text
python3 -B /Users/mkoslacz/Workspaces/claude/claude-skills/references/lineage-profile.py \
  --root /Users/mkoslacz/Workspaces/claude/claude-skills \
  --samples 5 --linear-events 512 \
  --output /tmp/lineage-profile-final-main.json \
  --profile-output /tmp/lineage-profile-cprofile-final-main.json
```

- Report schema: `lineage-profile/v1`; 5 wall/CPU samples plus separate `cProfile` invocation per operation.
- Census: 14 routine commands, 7 explicit recovery-only commands, 21 dispatcher commands; 27 measured public operations.
- Linear history: exactly 512 events / 596,330 event bytes. The other templates cover fresh-root, document-heavy, wide case/attempt, branch/reconciliation, literal two-repository multirepo, and retry/regression shapes.
- Raw JSON: `/tmp/lineage-profile-final-main.json` → `sha256:db9518e7182af28164979fad0791942e64f2aadc8f44d1c9f54b56d5fe9eb9c1`; internal profile digest `sha256:5d9afc1c92fe8decc43e53ce9423f13025b1dfa93f5c21b3b98246c5717699a6`.
- Separate `cProfile` extraction: `/tmp/lineage-profile-cprofile-final-main.json` → `sha256:ca7b33fa38e56ac75e7846e4b64538b27249101dc957b36c56a8269675becf05`.
- Isolation: readers prove immutable templates unchanged; writers use fresh temporary copies, validate their declared event delta and lint the copy. The working root’s tracked content remained unchanged; filesystem cache is explicitly uncontrolled.

The scaled fixture makes the current costs attributable rather than declaring a performance repair. At 512 events, `load_graph` median wall time was 32.689 ms, `graph_heads` 33.218 ms, `append` 67.727 ms and the expected-stale conflict path 101.051 ms. Inclusive phase totals identify full replay, event bytes/validation, candidate replay and head/CAS as the main measured contributors; no cache, index or projection policy was changed in this integration.

## Quality gates

- `python3 -m unittest discover -s tests -t .` — 731 passed, 1 skipped
- `python3 -m ruff check . --cache-dir /tmp/claude-skills-ruff-cache` — passed
- `python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache` — passed
- redirected-cache coverage run — 731 passed, 78.6% total coverage

## Boundary

This receipt records a cherry-pick and diagnostic implementation only. It is not a verification, case closure, deployment, or live proof.

`ROUTE CHANGE from the recorded hypothesis: none.`
