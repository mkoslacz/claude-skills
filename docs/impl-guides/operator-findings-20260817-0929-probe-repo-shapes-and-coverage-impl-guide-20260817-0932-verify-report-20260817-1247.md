# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-17 12:47:00
- **Branch:** main
- **Commit:** `2e9de70152b43a8f9fe10425fa776c24da4cec9d` — docs: record the repo-shape, coverage and effect-reader implementation
- **Impl guide:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1149.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-01`, `…#IMPL-02`, `…#IMPL-03`, `…#IMPL-04`, `…#IMPL-05`, `…#IMPL-06`, `…#IMPL-07` (all seven; initial/full attempt)
- **Source reports:** `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md`, `docs/audits/latest-changes-review-20260816-2146.md`, `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md`, `docs/audits/outcome-review-code-review-report-v13-20260817-0120.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 8.2.0
- **Reasoning tier applied:** verifier model half **Opus 5**; the effort half was **not resolvable
  from inside this session** — the launching call carried no per-agent `effort`, so the effort
  coordinate collapses to the orchestrator's own session-wide value, which this session cannot read
  back. Recorded as unresolved rather than guessed, per `references/runtime-execution.md`'s
  off-scale branch. The strongest implementing rung in the report under test is Opus 5 at effort
  `high` (IMPL-01/02/03/05); the model half here is therefore at least as strong, and the effort
  half is stated as unknown rather than claimed to dominate. Never `economy`.
- **Managed-probe capacity evidence:** `not applicable` — no managed production probe was allocated
  for this verification. Every measurement below ran the real `ScratchWorkspace` API against
  **disposable repositories created under the platform temporary root**, never against this
  repository, so no managed lease, owner, or lock was taken on the source tree.
- **Managed-probe owner closeout:** `not applicable` — no verifier owner was allocated against the
  source repository (see above).
- **Source-integrity evidence:** `git status --porcelain` empty before and after every measurement;
  `git log -1` unchanged at `2e9de70…`; no measurement wrote inside this repository. The one
  deliberate write — the inertness probe in `## Probe results` — was staged, measured, then
  `git rm --cached` + deleted, with `git status --porcelain` re-read empty afterwards.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD`
  → `finding guard: ok (576 findings, 331 cards, 220 open); compared 557 of 557 artifacts against
  the base` on the committed tree, and `ok (580 findings, 331 cards, 219 open); compared 558 of 558
  artifacts` re-run with this report staged, as the staged-artifact rule requires.

### The one unmet DoD point

`IMPL-06`'s first DoD bullet reads "The new assertion reddens when an absolute-line-range reader is
introduced into a post-rule report, **and passes on the committed corpus**". The first half holds
(`PROBE-V1`). The second half holds only for the corpus as it stood at the moment of measurement:
re-measured the way CLAUDE.md requires — with the round's own downstream artifact staged — the
assertion does not pass, and it will not pass for any conforming report ever written. 27 of 28 DoD
points are met; that one is `IV-01`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Implemented | 6 (86%) |
| ⚠️ Partial | 1 (14%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 28 |
| DoD points met | 27 (96%) |
| Tests required | 8 new card-mandated cases |
| Tests existing | 8 (100%) |
| Tests passing | 918 / 918 Python **before this report existed**; 917 / 918 with this report staged (see `IV-01`); 301 / 301 Node (4 skipped) |
| Branch coverage (changed files) | `references/scratch_workspace.py` 82.4895% (floor 82); `references/finding_guard.py` 93% (floor 91); `tools/*` 86% (floor 83); `references/review-cycle-phase-contract.py` 85% (floor 85) |
| Mutation score (changed files) | N/A — no Python mutation harness is configured |
| New findings (holistic audit) | 4 |

## Completion score: 92.9%

(6 × 1.0 + 1 × 0.5) / (7 − 0) × 100 = 92.9%

**The one dirty card was found only because this report was staged and the suite re-run with it in
place** — the measurement CLAUDE.md mandates and the round under test could not have made, because
its own implementation report carries no `## Expected effects` section and therefore never entered
the new guard's subject set. Read `IV-01` before anything else in this report.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-01` | verified | `cb9d71c`; independently reproduced on a disposable repository with a marker smudge program and a real `git-lfs` install — ambient control expanded a 20 B blob to 29 B and ran the program, and the LFS control wrote into the source `.git/lfs`; the managed run admitted, materialised 20 B raw and a 130 B pointer, never ran the program, and left the source `.git` per-entry byte-identical with **0** config-write calls |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-02` | verified | `cb9d71c`; source-report shape reader prints `admitted` for `sparse`; an input inside the cone materialised end to end with `method` naming the full-tree upper bound; an input outside the cone refused `required checkout input did not materialize as a regular file: outside/target.txt`; the same guard fired on a **non-sparse** repository |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-03` | verified | `cb9d71c`; shape reader prints `admitted` for `encoding`; independently measured estimate 3587 B ≥ 2317 B on disk with a UTF-16 path at 1002 B under a `500*4+4` bound; `method` counted `1` encoding-bounded and `1` CRLF-bounded path on a tree carrying both; the derivation sits in `_encoding_worst_case`'s own docstring |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-04` | verified | `cb9d71c`; independent AST-over-coverage read of `main()` shows every statement covered except one `# pragma: no cover` argparse-invariant `return 2`; `_run_main_in_process` patches `sys.argv` and both streams through context managers; the six pre-existing subprocess call sites remain and the whole 918-test suite is green |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-05` | verified | `cb9d71c`; independently recomputed 94/143 unexecuted arms (from 121/148) with the per-function split the report claims — `_repair_exact_relocated_git_pointer` 2, `_sanitize_worktree_attributes` 3, `_snapshot_declared_overlays` 5, `_estimate_checkout_capacity` 8; sampled the refusal tests and they drive `recover_stale_workspaces` and `ScratchWorkspace`, with private calls used only as assertion helpers |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | partial | `cb9d71c`; the prospective guard is real and non-inert (see `PROBE-V1`), the subject set and pre-rule boundary are both derived, and all six corrected readings reproduce — but the companion regression proof carries `assertEqual(post, [])`, which forbids **every** post-rule report from carrying an `## Expected effects` table at all, not merely a violating one. Staging this verification report turns the full Python suite red. Carried by `IV-01`; secondary gap in the predicate's own pattern carried by `IV-02` |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-07` | verified | `cb9d71c`; `--fail-under=82` exits 0 and `--fail-under=83` exits 2 against the re-measured 82.4895%, so the floor is the rounded-down value; the floor reads `82` in all four published copies and `tests.test_version_consistency` is green (13 tests), including `test_every_documented_gate_block_copy_is_identical` |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1149.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
- Attempted set: all seven `…-0932.md#IMPL-01` … `#IMPL-07`
- Re-measured set: all seven (first pass — no prior verification exists, so nothing abstains)
- Cumulative verified set: all seven

### Input validation

- The implementation report is committed at `2e9de70`, its `Source guide` and `## Handoff` name the
  exact guide argument, and every `## Card results` ref belongs to it.
- Neither guide nor implementation report carries a Goal package; both record `Goal doc: none`,
  `First guide: none`, `Parent cycle: none`, `Severity floor: medium`, `Start profile: default` —
  agreeing byte-for-byte on the five values.
- The attempted set is explicit, duplicate-free, contains no card outside the guide, and equals all
  seven initial target cards (first pass).
- It names `Previous verification-chain head: none`, correct for a first pass.
- Git ancestry: guide committed at `96e6ce5` (2026-08-17 09:33:31), implementation report at
  `2e9de70` (2026-08-17 12:12:03); `git log --oneline` places `96e6ce5` → `cb9d71c` → `2e9de70` in
  that order, so the report commit is strictly newer than the guide commit.

---

## Source-report expected effects, re-read

The source report's `## Shape reader` block was run **verbatim** from the repository root, once per
shape, and the `OP-04` reader was run as written (its `coverage run` half executed as its own step,
producing the `.coverage` data the other two halves then read).

| Source finding | Value at emission | Value now |
|---|---|---|
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-01` (`custom-filter`) | `refused: custom checkout filters cannot be estimated safe` | `admitted` |
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-01` (`lfs`) | `refused: Git LFS materialization is disabled because work` | `admitted` |
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-02` (`sparse`) | `refused: core.sparseCheckout materializes only part of th` | `admitted` |
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-03` (`encoding`) | `refused: Git working-tree-encoding checkout transform can` | `admitted` |
| `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md#OP-04` | `TOTAL 1933 360 674 152 78.6728%` and `121/148 never execute` | `TOTAL 1953 296 674 132 82.4895%` and `94/143 never execute` |

All four shapes moved from a named refusal to `admitted`, and the coverage figure moved from
78.6728% to 82.4895% against a floor the round set at `82` — below the measured figure, which is the
direction the previous round learned the hard way. Every observable moved in the intended direction;
none returned a value byte-identical to emission.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-V1` | `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | a new tracked post-rule report under `docs/audits/` | absent → one `## Expected effects` row whose `Read how` pins an absolute line range into `references/scratch_workspace.py` | `git add docs/audits/zz-verifier-inertness-probe.md && python3 -m unittest tests.test_report_content_contract.AbsoluteLineRangeInExpectedEffectsTests` | match | `test_no_post_rule_read_how_cell_pins_an_absolute_line_range`, `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` (2 of 5; baseline 0 of 5) |

The probe file was never committed: it was `git rm --cached`'d and deleted immediately after the
measurement, and `git status --porcelain` was re-read empty. Its whole purpose was to prove the
guard is not inert **from outside the suite**, using a subject the guard was never told about — the
subject set really is derived, and a brand-new tracked report enters it automatically.

`references/scratch_workspace.py` was not mutation-probed here: this verification instead
re-executed the module's real behaviour end to end against purpose-built disposable repositories
(`## Independent measurements`), which is stronger evidence for a materialisation contract than a
source revert would be.

---

## Independent measurements

Everything below was executed by this verifier against disposable repositories under the platform
temporary root; none of it reads the implementation report's claims.

### The IMPL-01 safety claim, adversarially

A disposable repository declared two drivers: `expando`, whose configured smudge program appends to
a witness file outside the repository and prefixes the blob, and `lfs` on a pointer path — with a
**real `git-lfs` installed on this host**, so the LFS driver is live rather than simulated.

| | control (ambient `git worktree add`) | subject (`ScratchWorkspace.prepare()`) |
|---|---|---|
| `a.txt` (20 B blob) | 29 B, `b'EXPANDED:line\nline\nline\nline\n'` | 20 B, byte-identical to the raw blob |
| project smudge program ran | **yes** (witness file written) | **no** (witness file absent) |
| `big.bin` | checkout aborted; `git-lfs` fetched and failed | 130 B, pointer file preserved |
| source `.git/lfs` | **changed** (`git-lfs` wrote `logs/` and `tmp/` into it) | unchanged |

Subject run, further: `admitted = True`, `neutralized_filters = ('expando', 'lfs')`,
`lfs_bytes = 0`. A second `prepare()` — the `reset --hard` materialisation point — produced the same
20 B raw blob and again did not run the program.

**Per-command, and nothing shared.** Recording every `git` argv the module issued: 25 calls, of
which exactly 3 carried filter overrides — one `worktree add` and two `reset --hard` (one per
`prepare()`) — each as argv `-c` words
(`filter.expando.process=`, `.clean=`, `.smudge=`, `.required=false`, and the same four for `lfs`).
**Zero** config-write calls were issued, and the source repository's local config still lists only
the project's own `filter.expando.*` keys, unchanged. A per-entry listing of the whole source `.git`
before and after the probe differs by nothing: `added = []`, `removed = []`, `changed = []`.

### The estimate is never smaller than what lands

A disposable repository carrying a filtered path, a `working-tree-encoding=UTF-16` path and a
`text eol=crlf` path:

- logical estimate **3587 B** vs **2317 B** actually on disk;
- the filtered path landed at exactly its 500 B blob size, program not run;
- the UTF-16 path landed at 1002 B under the `500 * 4 + 4 = 2004` bound;
- `method` reported `working-tree-encoding worst case … applied to 1 paths` and
  `CRLF worst case … applied to 1 paths`, so the two bounds are counted separately and compose.

### The sparse-checkout post-allocation check

- target **inside** the cone: admitted, materialised, `method` carries `full-tree figure is an
  upper bound`;
- target **outside** the cone: refused with `required checkout input did not materialize as a
  regular file: outside/target.txt` — the path is named;
- **non-sparse** repository with the same declared input made unreadable: the identical refusal
  fired, so the check is not conditioned on the sparse config, exactly as the card required.

### IMPL-05's unreachability claims, checked rather than accepted

I recomputed the arm census from the coverage data with an AST ownership map and reproduced the
report's numbers exactly (94 unexecuted of 143 total; the four named functions at 2, 3, 5 and 8).
Reading the eight `_estimate_checkout_capacity` arms against what real Git can emit:

- `ls-tree -r` never lists tree entries, so mode `040000` cannot appear; the gitlink case
  (`commit` + `160000`) is handled on its own branch before the mode check;
- the remaining producible modes are exactly the three the allow-set names, so
  `unsupported checkout entry mode` is unreachable;
- the size column is an integer for every entry that reaches the `int()` call, because the two
  entry kinds whose size column is `-` were already consumed;
- `ls-tree`'s mode and SHA fields are ASCII by construction, and its `-z` record shape always yields
  four fields plus a tab;
- `check-attr --stdin -z` emits exactly three fields per (path, attribute) over a duplicate-free
  path list, so neither the count mismatch nor the ambiguity nor the incompleteness arm can fire.

**The implementer did not give up here.** Reaching these arms genuinely requires substituting the
`git` binary, which no public entry point permits, and the card explicitly forbade manufacturing a
private call. The judgement is correct — but it is also a real, unmeasured surface, which is why
`IV-03` below carries it forward as a testability finding rather than letting it rest in a
deviation bullet.

Sampling the arms the round *did* reach: `test_relocated_pointer_repair_refuses_every_ambiguous_pointer`
drives ten pointer shapes through the real `recover_stale_workspaces` entry point against a
genuinely relocated stale lease, and asserts the destructive pair stays unreached. Private
`scratch_workspace._*` calls appear in the new tests only as assertion helpers (`_path_metadata`,
`_encoding_worst_case`, `_line_ending_worst_case`, `_owner_path_name`), never as a route to a
refusal.

### IMPL-06's guard: derived and non-inert, and blocking every future report

- **Non-inert:** `PROBE-V1` above.
- **Subject set derived:** every tracked `docs/` report carrying an `## Expected effects` table,
  enumerated from `tracked_markdown_records()`; the `Read how` column is located by its own header
  cell. My planted report appeared in the subject set without being named anywhere.
- **Boundary derived:** `paths_added_before(LINE_RANGE_RULE_COMMIT, subtree="docs")` computes
  ancestry against `96e6ce5` with two Git calls; no path list.
- **Waiver:** deliberately absent rather than empty, with the module comment recording the
  self-invalidating shape a future genuine case must take. Nothing to go stale.
- **The four corrected effect readings** in the implementation report were re-run and every one
  reproduced its recorded value: `.scratch-child-bin`; `['normalize', 'block', 'text_join']`; and
  the `unwritable` (2 tests), `peer` (2 tests), `interrupt` (1 test) and `shrinks` (1 test)
  selections all green.
- **But the companion regression proof over-asserts, and that is `IV-01`.** Its last line is
  `self.assertEqual(post, [])` under the comment "none of this leaked into the post-rule set". `post`
  is not the violating post-rule reports — it is *every* post-rule report carrying an
  `## Expected effects` table, violating or not. The intended subject is the filtered set the same
  method already computes for the pre-rule half. As written, the first report written after the rule
  commit that carries an expected-effects table reddens the suite whatever its cells say, which is
  every review, verification and outcome report this toolkit emits. Measured: with this report
  staged, `test_no_post_rule_read_how_cell_pins_an_absolute_line_range` passes (my cells are clean)
  while `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` fails on the equality above,
  naming this report path.
- **Why the round could not see it.** Its own implementation report has no `## Expected effects`
  heading — it records the corrected readings under a differently-headed table — so staging it, which
  the round did correctly, put nothing into the guard's subject set. The staged-artifact rule was
  followed; the artifact simply was not a subject. The first artifact that *is* one is this report.

---

## Holistic audit

### Consistency across cards — ✅

The three cross-card collisions the implementation report describes (entrypoint tests encoding the
pre-`IMPL-01` refusal contract) are repaired in the tree: the file's estimator cases now assert
admission and the LFS one keeps its `.git/lfs` snapshot assertion, so the property the old refusal
protected survives the shape being admitted. `IMPL-07`'s floor was re-measured after that repair and
82.4895% is what I measure now, so the recorded floor is against a fully green suite.

### Regressions — ⚠️

Full Python suite `Ran 918 tests in 695.211s … OK` against the committed tree at `2e9de70`, and the
full Node suite green twice at `# fail 0`. **Re-run with this report staged, the Python suite is
`FAILED (failures=1)`** — `IV-01`. That is not a defect of this report: the failing assertion rejects
the *existence* of a post-rule expected-effects table, and this report is simply the first artifact
to be one. Any conforming report reproduces it, which the `IV-01` expected-effect reader demonstrates
against a purpose-built conforming subject.

No card an earlier committed report marked `verified` was downgraded — there is no earlier
verification report for this guide, so the optimistic-closure regression rule has no subject; `IV-01`
carries `IMPL-06`'s dirty row regardless, naming the card ref by itself in its `Source` cell.

### Missed aspects — ✅

The source report's `## Boundary` requires that after this work "an unreadable attribute state, an
unsupported tree entry and an unmeasurable tree listing must still refuse by name." All three still
refuse: those are precisely the eight arms enumerated above, still present and still named. The
report's instruction to "record the neutralised filter names in the estimate's `method`" is
satisfied and independently observed. `LCR-18` (the in-process harness) and the four `EFF` refs are
addressed by `IMPL-04` and `IMPL-06` respectively.

### Implementation cleanliness — ✅

`git diff 96e6ce5..HEAD` touches nine files, all named in card scopes plus the implementation report
itself. No `TODO`, `FIXME`, `XXX`, `breakpoint(`, or `pdb` in the added Python lines; no
commented-out code; the deleted `_lfs_materialized_size` is removed rather than left dead, with the
reason recorded in Deviations. Documentation moved with the change: the floor is updated in all four
published copies.

Two small accuracy slips in the committed evidence, recorded here rather than as findings because
neither changes a behaviour or a decision: the implementation report's gate block reads
`305 tests, 300 pass, 0 fail, 4 skipped` where the suite reports **301** passing plus 4 skipped
(305 total), and its `Final tests` line repeats the 300. The derivation docstring inconsistency is
material enough to carry forward and is `IV-04` below.

### Quality metrics — ⚠️

Every command in the documented block, both halves, run by this verifier. Everything is green on the
committed tree; the one red line is the staged re-run that `IV-01` explains.

```text
python3 -m coverage run --branch -m unittest discover -s tests -t .                                → Ran 918 tests, OK (committed tree)
python3 -m unittest discover -s tests -t .   (re-run with THIS report staged)                      → FAILED (failures=1) — IV-01
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91                 → 93%, rc=0
python3 -m coverage report --include='tools/*' --fail-under=83                                     → 86%, rc=0
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=82             → 82%, rc=0
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83             → rc=2 (boundary confirmed)
python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85    → 85%, rc=0
python3 references/finding_guard.py check --root . --base HEAD → ok (576 findings, 331 cards, 220 open); 557 of 557 artifacts
python3 tools/skill_payload_budget.py                          → rc=0 (two recorded exemptions, neither stale)
python3 -m ruff format --check .                               → 126 files already formatted
python3 -m ruff check .                                        → All checks passed!
python3 -m mypy                                                → Success: no issues found in 6 source files
git ls-files -z -- '*.sh' | xargs -0 shellcheck --severity=error → rc=0
node --version (PATH=/usr/local/opt/node@22/bin:$PATH)         → v22.22.3
npm ci                                                         → found 0 vulnerabilities
node quality/check-npm-audit.js …                              → accepted 0 advisory paths, 0 approved exceptions, rc=0
npm run test  (run 1)                                          → 305 tests, 301 pass, 0 fail, 4 skipped
npm run test  (run 2)                                          → 305 tests, 301 pass, 0 fail, 4 skipped, rc=0
npm run test:coverage                                          → status "passed", 305 tests, receipt emitted, rc=0
npm run format:check                                           → All matched files use Prettier code style!
npm run lint                                                   → rc=0
```

**The recorded Node flake did not reproduce, and the machine was the opposite of quiet.** The
implementation report attributes one unidentified `# fail 1` to CPU contention and says a re-run on
a quiet machine was green. This host was never quiet during verification: a Flutter/Dart toolchain,
an Xcode Swift build and an unrelated gateway process were all running, and the two Node runs
started at 1-minute load averages of **49.36** and **75.45** — far heavier contention than the
report describes. Both were `# fail 0`, as was the coverage run of the same 305 tests. So this
verification is **negative evidence against** a contention-sensitive Node test at this severity: I
could not reproduce the failure under worse conditions than produced it. That is not proof no Node
test is timing-sensitive — the original failing case was never captured, so there is nothing to
re-run directly — and the report was right to record it rather than hide it.

### Security & performance of new code — ✅

The change **removes** an execution path rather than adding one: a project-controlled smudge program
that previously would have run on any repository the estimator admitted now never runs, and the
neutralisation is expressed as argv words for one command, so nothing shared is written. Filter-name
handling fails closed: `_declared_filter_name` refuses a name that is undecodable, empty, longer than
128 bytes, or carries `=` or a control byte — exactly the values that could not be expressed as one
`-c` override and would silently leave the project's program in charge. The name is always used as
the middle of a `filter.<name>.<key>=` literal, so a leading `-` cannot become a separate argument.
No new loop, retry, or unbounded query is introduced.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression / over-assertion | ❌ crit. | `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | `tests/test_report_content_contract.py` (`AbsoluteLineRangeInExpectedEffectsTests.test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing`) | The test closes with `self.assertEqual(post, [])`. `post` is every **post-rule** tracked `docs/` report carrying an `## Expected effects` table — not the violating subset the neighbouring pre-rule half filters with `pins_absolute_line_range`. The assertion therefore forbids any report written after the rule commit from carrying an expected-effects table at all, whatever its cells say. Since every review, verification and outcome report this toolkit emits carries one, the next such report reddens the mandatory Python gate permanently: measured now, staging this verification report takes the suite from `Ran 918 tests, OK` to `FAILED (failures=1)` on exactly this assertion, while the prospective guard beside it passes. | Filter before asserting — compare the post-rule reports whose cells satisfy `pins_absolute_line_range` against `[]`, mirroring the `violating = {…}` comprehension the pre-rule half already builds, so the claim becomes "no post-rule *violator*" rather than "no post-rule report". Then add a case that stages a **conforming** post-rule report with an expected-effects table and asserts the suite stays green — the direction this round had no subject for, because its own implementation report carries no such heading. |
| IV-02 | Guard gap | ⚠️ med. | `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06` | `tests/test_report_content_contract.py` (`ABSOLUTE_LINE_RANGE`) | The absolute-line-range pattern requires **both** bounds to be two or more digits (`\d{2,}` twice), so an ordinary single-digit start slips through: a `Read how` cell pinning lines 5 through 40 of `references/scratch_workspace.py` with `sed`, or the equivalent `5<=n<=40` line-index comparison naming a repository file, is admitted by `pins_absolute_line_range`. That is the same defect class the guard exists to stop — the class that already cost three lost effect readings — merely spelled with a smaller first number. | Relax both alternatives to `\d+` and re-measure the pre-rule floors, which can only rise; keep the "names a repository path" narrowing that suppresses bare comparison chains, and add a single-digit pair to the constructed both-directions predicate test that already pins the two measured shapes. |
| IV-03 | Unmeasured safety surface | ⚠️ med. | IMPL-5 | `references/scratch_workspace.py` (`_estimate_checkout_capacity`) | Eight of eight `raise ScratchWorkspaceSafetyError` arms in this function never execute, and I confirmed independently that none is reachable through any public entry point: each needs malformed `git ls-tree` or `git check-attr` output that real Git cannot emit. This is the function that decides whether the module proceeds to `git clean -ffdx` and `worktree remove --force`, so no gate would notice a refactor deleting or inverting one of its refusals. The implementation report names this correctly as a candidate for a later round; it is recorded here so it exists as work rather than as a deviation bullet. | Give the estimator an injectable Git-listing seam — the shape `_capacity_estimator`, `_probe_spec_validator` and `_disk_usage_reader` already establish on `ScratchWorkspace.__init__` — so a fixture can feed malformed listings through the real public route without a fake `git` on `PATH`, then drive all eight arms. Do not reach in and call the private helper: that would prove the arm exists, not that a caller reaches it. |
| IV-04 | Evidence inconsistency | ⚠️ low | IMPL-1 | `references/scratch_workspace.py` (`_filter_neutralization_config` docstring) | The docstring that justifies why neutralisation is trusted records "the ambient checkout wrote 40 bytes and ran the program" for an 18-byte blob. The same single measurement is recorded as **43 bytes** in the source report's `## Context measured before writing this report`, in the guide card's `#### Context`, and in the result commit's own message. One of the four is wrong, and the docstring is the copy a future reader of the mechanism meets first. | Re-run the original 18-byte expanding-smudge measurement and make the docstring carry the value the source report and commit message carry, or state explicitly that the docstring describes a different program. The bound's conclusion is unaffected either way; the point is that a derivation must not contradict the evidence it cites. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-01` | whether a **conforming** post-rule report carrying an `## Expected effects` table keeps the report-content contract green | from the repository root, build a fresh disposable subject, stage it, measure, then restore — one line, run as written: `python3 -c "import pathlib;p=chr(124);rows=['# conforming probe','','## Expected effects','',p.join(['','Finding','Observable','Read how','Value at emission','']),p.join(['','---','---','---','---','']),p.join(['','docs/audits/zz-conforming-probe.md#XX-01','a thing','run the toolkit test suite','none',''])];pathlib.Path('docs/audits/zz-conforming-probe.md').write_text(chr(10).join(rows)+chr(10))" && git add docs/audits/zz-conforming-probe.md && python3 -m unittest tests.test_report_content_contract.AbsoluteLineRangeInExpectedEffectsTests; git rm -q --cached docs/audits/zz-conforming-probe.md; rm -f docs/audits/zz-conforming-probe.md` | `FAILED (failures=1)` — `test_the_pre_rule_corpus_would_have_failed_and_is_load_bearing` fails on `assertEqual(post, [])`, naming the probe report even though its single `Read how` cell violates nothing |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-02` | whether the shipped `pins_absolute_line_range` predicate classifies a single-digit-start absolute line range naming a repository file as a violation | from the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_report_content_contract import pins_absolute_line_range as p;lo,hi=5,40;print(p(f'sed -n {lo},{hi}p references/scratch_workspace.py'), p(f'{lo}<=n<={hi} in references/scratch_workspace.py'))"` | `False False` — both shapes admitted |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-03` | how many of `_estimate_checkout_capacity`'s own `raise ScratchWorkspaceSafetyError` arms never execute in the full suite, located by walking to that function by name rather than by any line window | from the repository root, first `python3 -m coverage run --branch -m unittest discover -s tests -t . >/dev/null 2>&1`, then `python3 -c "import ast,coverage,pathlib;c=coverage.Coverage();c.load();d=c.get_data();p=[f for f in d.measured_files() if f.endswith('scratch_workspace.py')][0];ex=set(d.lines(p) or []);src=pathlib.Path('references/scratch_workspace.py').read_text();fn=[n for n in ast.walk(ast.parse(src)) if isinstance(n,ast.FunctionDef) and n.name=='_estimate_checkout_capacity'][0];arms=[i+1 for i,l in enumerate(src.splitlines()) if 'raise ScratchWorkspaceSafetyError' in l and fn.lineno<=i+1<=fn.end_lineno];print(f'{len([n for n in arms if n not in ex])}/{len(arms)}')"` | `8/8` |
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-04` | the byte figure the `_filter_neutralization_config` docstring attributes to the ambient checkout, read from the symbol itself rather than from any position in the file | from the repository root: `python3 -c "import re,sys;sys.path.insert(0,'references');import scratch_workspace as s;print(re.findall(r'ambient\s+checkout\s+wrote\s+(\d+)\s+bytes', s._filter_neutralization_config.__doc__))"`, compared against the figure in `docs/audits/operator-findings-20260817-0929-probe-repo-shapes-and-coverage.md` `## Context measured before writing this report` | `['40']` in the docstring against `43` in the source report |

Each `Read how` is executable as written from the repository root; `IV-01`'s carries its own fresh
disposable subject and its own restore, and the other three need no fixture. None pins an absolute
line range into a file, and none is written so that widening `IV-02`'s pattern would later make this
table fail its own guard.

---

## Recommendation

⚠️ **Selective repair required** — exact repair set `IMPL-06` remains on
`docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`.
Run
`/start-impl docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md IMPL-06 docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`.

This is the single route, and it is the urgent one: until `IV-01` is repaired the mandatory Python
gate is red for **any** newly written report, so no other lifecycle work in this repository can be
committed cleanly. `IV-01` and `IV-02` are both defects of `IMPL-06`'s own deliverable and belong in
that repair; `IV-01`'s row exists because a dirty card row must be carried by a finding that names
the card, not because a dirty row alone justifies an IV.

`IV-03` and `IV-04` are genuinely new lineage outside any card's DoD. They go through
`/impl-guide docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md low`
— at the `medium` floor this round used, `IV-04` would not become a card — but only **after**
`IMPL-06` converges through a fresh independent verification. Do not open that guide first.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- **RESOLVED, remove:** nothing in `## Current state` claimed the refused repository shapes as a
  known issue, so there is no entry to retire.
- **ADD to `## Gotchas`:** a `.gitattributes`-declared checkout filter — Git LFS included — is now
  neutralised per command at `worktree add` and at every `reset --hard`, so a filtered path
  materialises as its raw blob at exactly its `ls-tree` size and no project program runs. The
  overrides are argv `-c` words; writing them into shared or repository-level Git configuration is
  forbidden and would also leak into the operator's own work.

- **ADD to `## Gotchas`** (`IV-01`, until repaired): the report-content contract currently refuses
  **every** post-rule report carrying an `## Expected effects` table, not only a violating one. Any
  newly written review, verification or outcome report turns the mandatory Python gate red. Repair
  `IMPL-06` before writing another lifecycle artifact.

### Pattern Clarifications

- `## Gotchas`, absolute-line-range readers: the rule CLAUDE.md states in prose now has a mechanical
  guard, but it only catches two-or-more-digit bounds (`IV-02`). Until that is widened, the prose
  rule remains the binding one — do not read a green suite as proof a `Read how` is admissible.
- `## Conventions`, the staged-artifact rule: staging the round's own artifacts is necessary but not
  sufficient. `IMPL-06` staged its implementation report exactly as required, and the report was
  still not a **subject** of the new guard, because it carries no `## Expected effects` heading. When
  a round adds a content gate, stage an artifact that actually enters that gate's subject set —
  ideally a conforming one, so the gate is measured in both directions rather than only the
  violating one.

### New Patterns to Document

- **Post-allocation required-path existence check** (`_assert_required_paths_materialized`): spec
  validation reads targets with `cat-file blob`, so a path the pinned tree carries is admitted
  whether or not the checkout materialises it. The check runs unconditionally, not only under
  sparse checkout, and refuses naming the exact missing path.
- **Per-command filter neutralisation** (`_filter_neutralization_config`): empty
  `process`/`clean`/`smudge` plus `required=false`, built once from the same attribute read that
  produced the estimate and carried on `CheckoutEstimate.neutralized_filters`, so the number and the
  overrides that make it true cannot drift apart.

## Suggested Memory Updates

- **Preference confirmed:** a new content gate is only measured once an artifact that *is* one of its
  subjects has been staged against it. "I staged the round's artifacts" and "the gate saw a subject"
  are different claims, and this round shows the gap between them is where a suite-reddening defect
  hides.
- **Anti-pattern observed (verification-side):** a `.git`-administration integrity digest taken
  around a probe is worthless if the harness itself issues Git commands between the two snapshots —
  my first run reported `.git/lfs` "changed" purely from my own interleaved `git status` /
  `for-each-ref` calls refreshing the index. Take the per-entry listing immediately either side of
  the subject, and diff entries rather than one rolled-up hash, so the answer names what moved
  instead of only that something did.

## Next step

`/start-impl docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md IMPL-06 docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`

## Handoff
- Source: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-impl-report-20260817-1149.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-01`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-02`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-03`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-04`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-05`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-06`, `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md#IMPL-07`, IV-01, IV-02, IV-03, IV-04
- State: `partial`
- Evidence: `2e9de70152b43a8f9fe10425fa776c24da4cec9d`; `python3 -m coverage run --branch -m unittest discover -s tests -t .` → 918 passing on the committed tree and `FAILED (failures=1)` with this report staged, plus the four shape readings, the `82.4895%` / `94/143` coverage reading, the adversarial marker-smudge and LFS reproduction, and both halves of the documented quality-gate block green on Node 22
- Next: `/start-impl docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932.md IMPL-06 docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
