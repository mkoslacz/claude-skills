# Implementation Report — lineage graph profiling

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_graph_profile_plan_20260729` at
  `sha256:197e4d9741774cb4267c40627f52eafb5c447d4e0e0487033df106c8966c8f91`;
  its sole defect case, `case_bc794ebd44bd8ece0c109cd4`, remains open pending
  `/impl-verify`.
- **Source:** `art_impl_20260729` at
  `sha256:94c4ff66c058a4a5d10ad3e05e5d427750e7ae379b8ae5cdbd4f972e591b5012`;
  source ref `sha256:2e4e33dc20fdbfee2d7c13d65086419c84cf317b8a083922d87fcce93f817baa`.
- **Graph frontier:** `evt_gp_integration_20260729`
  (`sha256:b32832b3053c80f6d8766f69a7a8de5a9d723de2304f6eb76eb4dcf5969b7203`).
- **Attempt:** `attempt_gp_a_lineage_profile`; hypothesis
  `hyp_d93c5e0ec02eff43`
  (`sha256:d93c5e0ec02eff433f0c6085d228c95c8e394e2e9ee920e6e25a982c8c305dfc`);
  root cause
  `sha256:8373941b3137630520b89fa9c981ac41ff5a932b908510f539071499b30a0844`.
  **Base / expected / result refs:**
  `sha256:f6d131e398bd870ab16dfe5ebb5c7c9f7da7a393b2daeeb94e6acfe261ea3763`
  → `sha256:e580f5418e4c5ab58cc47cfb72aa6805321790f300698d7aa38cd6ede6561280`.
  **Work state:** implemented. **Integration state:** cherry-picked.
  **Evidence digest:**
  `sha256:497b681ffda6a062aa2eced020a42b72294bd8ffb31c04c18008ab063b8a30f1`.
  **Route change:** `ROUTE CHANGE from the recorded hypothesis: none.`
- **Integration:** `evt_gp_integration_20260729`; `cherry_pick`; the same
  expected/result refs; attempt scope exactly
  `case_bc794ebd44bd8ece0c109cd4`; proof
  `run_graph_profile_integration_20260729` /
  `art_graph_profile_integration_20260729` at
  `sha256:4d1d89cf595dbfede012af0f5b0e7341a73d4ebebe8bb1440d938e4c2efd54c9`.
- **Movement records:** none.
- **Evidence/release boundary:** unverified; local branch only, not pushed,
  deployed, or live-verified.

## Semantic retrieval

- **Semantic summary:** The toolkit now derives and measures its full normal
  graph-operation surface on deterministic disposable ledger shapes. The
  historical per-event deep-copy term is not the current measured driver:
  at a 512-event linear history, full reader replay/validation and writer
  head-CAS/candidate-replay cycles are attributable separately. This is
  diagnostic evidence, not a performance closure.
- **Delivery state:** implemented and integrated; unverified and undeployed.
- **Provenance:** the sealed graph-profile guide, the source implementation
  report, commits `a35ad9427531ca6843e7fe25508d9900b55a4de8` and
  `75621a24a59871c5a3fa64551b4b14fe72353195`, and the raw profile files
  named below.
- **Retrieval terms:** lineage profile; full replay; 512 events; writer CAS;
  candidate replay; ingress stages; disposable fixtures; operation census.

## Summary

- **Source guide:** `docs/impl-guides/graph-profile-plan-art_graph_profile_plan_20260729.md`
- **Current-code snapshot:** `sha256:e580f5418e4c5ab58cc47cfb72aa6805321790f300698d7aa38cd6ede6561280`
- **Current graph at the measured checkout:** 503 event files; the timing
  fixture deliberately uses a comparable but fixed 512-event linear history.
- **Full matrix:** 27 public operations × 5 wall/CPU samples, one warmup each,
  and one separate `cProfile` invocation per operation.
- **Raw profile:** `/tmp/lineage-profile-final-main.json`, raw digest
  `sha256:db9518e7182af28164979fad0791942e64f2aadc8f44d1c9f54b56d5fe9eb9c1`;
  internal `profile_digest`
  `sha256:5d9afc1c92fe8decc43e53ce9423f13025b1dfa93f5c21b3b98246c5717699a6`.
- **Function-profile extraction:** `/tmp/lineage-profile-cprofile-final-main.json`,
  digest `sha256:ca7b33fa38e56ac75e7846e4b64538b27249101dc957b36c56a8269675becf05`.
- **Environment:** CPython 3.12.6, macOS 26.5.2 arm64, 12 CPUs; filesystem
  cache uncontrolled. No cold-cache, CPU-pinning, thermal, cross-host or
  service-level claim is made.
- **Cards:** 5 / ✅ 5 / ❌ 0 / ⏸️ 0.

## Derived operation census

The launcher derives the partition from `lineage.cli.SUBCOMMAND_HANDLERS` and
the actual `*/SKILL.md` command sites, so adding a dispatcher command without a
classification fails the contract test.

- **Routine dispatcher commands (14):** `append`, `impl-verify-record`,
  `ingest-findings`, `ingest-merged-review`, `ingest-proposal`,
  `ingest-review`, `lint`, `project-cases`, `record-integration`,
  `register-artifact`, `resolve`, `snapshot`, `verify-artifact`,
  `verify-snapshot`.
- **Recovery-only commands (7):** `init`, `recover-init`,
  `legacy-bootstrap-preflight`, `bootstrap-legacy-ledger`,
  `recover-legacy-bootstrap`, `verify-legacy-archive`, and
  `legacy-detached-verify-preflight`. They are declared with reasons and never
  run against the working ledger.
- **Measured routine registry (27):** baseline graph reads (linear,
  branch/reconcile and literal two-repository multirepo), heads, snapshots,
  document-heavy lint, all/one-case projection, all six resolver flows,
  artifact proof, four ordinary writer paths plus contention/CAS, and all six
  ingress variants.

## Shape inventory

| Shape | Events | Event bytes | Artifacts | Cases | Observations | Attempts | Purpose |
|---|---:|---:|---:|---:|---:|---:|---|
| fresh-root | 0 | 65 | 0 | 0 | 0 | 0 | ingress bootstrap |
| linear | 512 | 596,330 | 1 | 1 | 1 | 0 | scalable normal history |
| document-heavy | 10 | 11,227 | 2 | 2 | 2 | 0 | registered bytes and Findings parsing |
| wide | 42 | 58,450 | 2 | 9 | 9 | 9 | case/attempt projection |
| branch-reconcile | 9 | 10,991 | 1 | 1 | 1 | 0 | ambiguous then reconciled graph |
| multirepo | 7 | 7,355 | 1 | 1 | 1 | 0 | literal two-repository graph |
| retry-regression | 18 | 24,995 | 4 | 1 | 3 | 2 | writer/ingress retry behavior |

Two materializations of every template have identical normalized manifests.
Readers prove their template unchanged; every writer uses a fresh copy, checks
its declared event delta, and lints the resulting copy. The main root retained
its heads and tracked bytes before and after the full matrix.

## Results

| IMPL | Status | Delivered evidence |
|---|---|---|
| IMPL-1 | ✅ | Derived routine/recovery partition, public-operation registry, exhaustive dispatcher classification and skill-site census. |
| IMPL-2 | ✅ | Deterministic disposable templates for linear, document, wide, branch/reconcile, multirepo and retry shapes; structural isolation assertions. |
| IMPL-3 | ✅ | Opt-in named stages, wall/CPU aggregates, separate function profile, reader/snapshot/artifact coverage and no timing budget in tests. |
| IMPL-4 | ✅ | Public writers, expected stale conflict, all ingress variants and their full lifecycle stages on copied roots only. |
| IMPL-5 | ✅ | `lineage-profile/v1` schema, documented external invocation, full current-checkout matrix, raw digest, quality gates and honest verification boundary. |

### Operation medians

Wall / CPU medians in milliseconds; full raw samples, min/p95/max and function
rows are in the external JSON named above.

| Operation | Shape | Wall | CPU |
|---|---|---:|---:|
| `load-graph` | linear 512 | 32.689 | 32.688 |
| `load-graph-branch-reconcile` | branch | 0.762 | 0.761 |
| `load-graph-multirepo` | multirepo | 0.516 | 0.515 |
| `graph-heads` | linear 512 | 33.218 | 33.218 |
| `snapshot-create` / `snapshot-verify` | linear 512 | 0.715 / 0.721 | 0.715 / 0.721 |
| `lint-document-heavy` | document-heavy | 0.922 | 0.923 |
| `project-cases-all` / `project-cases-one` | wide | 3.383 / 3.393 | 3.382 / 3.393 |
| `resolve-root-review` / `resolve-merge-reviews` | fresh / wide | 0.071 / 3.164 | 0.070 / 3.163 |
| `resolve-impl-guide` / `resolve-start-impl` | wide | 0.738 / 3.145 | 0.738 / 3.145 |
| `resolve-impl-verify` / `resolve-redo-code-review` | wide | 1.395 / 0.715 | 1.394 / 0.715 |
| `verify-artifact` | document-heavy | 0.732 | 0.733 |
| `append` / expected-stale `append-conflict` | linear 512 | 67.727 / 101.051 | 67.663 / 100.747 |
| `record-integration` / `register-artifact` | retry | 3.087 / 2.488 | 3.076 / 2.466 |
| `impl-verify-record` | retry | 3.060 | 3.031 |
| `ingest-review-fresh` / `ingest-review-existing` | fresh / document-heavy | 3.441 / 7.607 | 3.350 / 7.584 |
| `ingest-proposal` | document-heavy | 7.618 | 7.594 |
| `ingest-findings-request` / `ingest-findings-document` | document-heavy | 3.489 / 4.357 | 3.441 / 4.334 |
| `ingest-merged-review` | document-heavy | 6.374 | 6.351 |

### Phase attribution

These are inclusive totals over every five-sample operation run, so they are
not additive. They show where time is observed, not an independent cost budget.

| Stage | Calls | Wall total (ms) | CPU total (ms) |
|---|---:|---:|---:|
| writer head/CAS | 55 | 538.356 | 538.314 |
| event replay | 260 | 375.411 | 375.420 |
| writer candidate replay | 100 | 369.141 | 369.077 |
| event bytes | 21,320 | 354.377 | 355.358 |
| event validation | 21,320 | 278.148 | 279.179 |
| event discovery | 315 | 107.628 | 107.650 |
| event JSON | 21,320 | 66.902 | 67.806 |
| request checks | 90 | 58.975 | 58.989 |
| ingress preflight / postflight / result projection | 30 / 30 / 30 | 55.109 / 27.265 / 14.337 | 55.106 / 27.266 / 14.340 |
| snapshot walk / hash | 25 / 430 | 15.917 / 8.223 | 15.920 / 8.257 |
| document hash / Findings parse | 180 / 115 | 4.254 / 4.015 | 4.251 / 4.023 |
| writer atomic write/fsync / lock wait | 65 / 110 | 5.124 / 0.184 | 2.277 / 0.185 |

The function profile corroborates the stage report: scaled `load_graph` invokes
`validate_envelope` 1,024 times and `apply` 512 times; normal `append` reaches
two graph builds, while the expected conflict has two lifecycle calls and three
graph builds. This is deliberate evidence of full public writer behavior, not a
private fast-path benchmark.

## Architectural changes

- `lineage/profile_harness.py` holds a typed public-operation registry,
  deterministic template builder and isolated runner; the explicit
  `references/lineage-profile.py` entry point is outside ordinary CLI protocol.
- Stage collection is opt-in and absent from normal CLI output. It covers event
  discovery/bytes/JSON/validation/replay, document hash/parse, snapshot,
  request checks, writer/CAS/final write and ingress boundaries.
- `--linear-events` records an exact scalable history count. Its default is
  512; test slices use a smaller explicit count instead of weakening the
  production evidence contract.
- `docs/lineage-profiling.md` explains the external-root invocation and the
  isolation/cache limitations. The ordinary graph CLI has no profiling flag.

## Quality gates

| Gate | Result |
|---|---|
| `python3 -m unittest discover -s tests -t .` | 731 passed, 1 skipped |
| `python3 -m ruff check . --cache-dir /tmp/claude-skills-ruff-cache` | passed |
| `python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache` | passed, 16 source files |
| redirected `COVERAGE_FILE=/tmp/claude-skills-coverage` run | 731 passed; 78.6% total |
| profile harness contract tests | 13 passed; census 14 routine / 7 recovery / 21 dispatcher |

## Warnings and limitations

- The historic lint warnings for older unadmitted findings remain; this run did
  not alter or retroactively admit another artifact's immutable rows.
- Timings are host-local evidence. Filesystem cache is uncontrolled, and no
  millisecond threshold is asserted in CI.
- The profile demonstrates that repeated replay remains structurally visible,
  but at this controlled 512-event shape the historical multi-second symptom
  was not re-produced. The profiler therefore neither closes the original
  defect nor invents a new cache/index repair without a verified product-level
  need.

## Deviations from plan

None. The planned diagnostic route shipped as written; no performance repair
was smuggled into the guide.

## Failed / skipped cards

None.

## Findings

No new standalone finding was admitted. The measured full-replay behavior is
the already-open source defect `case_bc794ebd44bd8ece0c109cd4`; its historical
symptom must be independently observed as resolved, persisting or inconclusive
by `/impl-verify`, not duplicated as a second case from this diagnostic report.

## Follow-up

- Run `/impl-verify` for this guide against the current carried-forward ref
  beginning at `sha256:e580f541…`. It alone may record `verified_resolved` for
  this defect case, and may instead return `persists` or `inconclusive`.
- Use the profiler output to select a future optimization only when a concrete
  workload and correctness-preserving target are established; do not infer a
  cache policy from one host-local timing matrix.
