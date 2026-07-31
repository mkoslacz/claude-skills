# Lineage diet — Step 5 verification run, measured (2026-07-31)

The "puść testowo" step of `docs/impl-guides/lineage-diet-plan-20260731.md`: one
real review → impl-guide → start-impl → impl-verify cycle on this repository,
against the lean root produced by Steps 2–4, with every number measured rather
than estimated.

Deliberately **not** admitted onto the lineage graph as a review: this document
records measurements, and the defects the run found were carried onto the graph
the way the contract requires — as findings-table rows in the artifacts the
cycle itself produced.

## What was run

| Stage | Artifact | Graph identity |
|---|---|---|
| Review | `docs/audits/code-review-report-v8.md` (areas 3 and 7) | `art_code_review_v8_20260731` / `run_code_review_v8_20260731`; 4 cases opened at `GENESIS` |
| Plan | `docs/impl-guides/lean-root-defects-art_lean_root_defects_20260731.md` | `art_lean_root_defects_20260731` / `run_lean_root_plan_r2_20260731` |
| Implement | `docs/impl-guides/lean-defect-repair-art_lean_defect_repair_20260731.md` | attempts `attempt_lean_ingress_staging`, `attempt_lean_cli_status`; integration `evt_lean_integration_20260731`; 6 cases opened from its findings table |
| Verify | `docs/impl-guides/lean-repair-verify-art_lean_repair_verify_20260731.md` | `art_lean_repair_verify_20260731`; 2 cases `verified_resolved`; 1 case opened from its findings table |

End state: 20 events, 4 artifacts, 5 runs, 2 attempts, 11 cases (9 open,
2 `verified_resolved`), `lint` `complete`, zero warnings.

## Measurement 1 — bytes written per cycle

| | Baseline (pre-diet) | Lean (this cycle) |
|---|---:|---:|
| Events | 945 / 2,086,878 B | 20 / 49,255 B |
| Caller-written staging | ~780 files / ~9.9 MB | **0 files / 0 B** |
| Snapshot manifests | 78 tracked / 3,036,934 B (mean 38,935 B each) | **0** |
| Bytes per event — event bodies | 2,208 B | 2,463 B |
| Bytes per event — staging | 10,476 B | **0 B** |
| **Total per event** | **12,685 B** | **2,463 B** |

**Per-cycle lineage overhead: 19.4% of baseline.** The plan's DoD asks for
≤ 20%, so this is met — but narrowly, and it is worth saying exactly where the
saving is and is not:

- **All of the saving is the removal of staging.** Snapshot manifests and
  caller-written request/receipt files were 83% of baseline lineage bytes. They
  are now zero, and the `pending/` directory ended this cycle empty.
- **Event bodies got slightly larger**, 2,208 → 2,463 B per event (+12%). Git
  ref sets are not shorter than the content digests they replaced, and the two
  ingress events dominate: `review_ingested` 9,513 B and `findings_observed`
  11,229 B, both proportional to the number of findings admitted (11 across the
  cycle). Nothing in Steps 2–4 targeted event size, and nothing reduced it.

The baseline figures come from the plan's own baseline table (12 MB / 1,731
files, 780 in `pending/`) cross-checked against the archived ledger at
`.review-lineage-archive/20260731-v4/` (945 events, 2,086,878 B measured) and the
tracked staging at commit `f012e74` (555 files, 4,508,442 B, of which 78 snapshot
manifests at 3,036,934 B).

## Measurement 2 — entry bytes per skill

`tools/skill_payload_budget.py`, the repository's own gate, run against a
worktree at the pre-diet commit `f012e74` and against `HEAD`. Static profile =
`SKILL.md` plus every distinct directly cited `references/*.md`.

| Skill | Baseline | Lean | Δ |
|---|---:|---:|---:|
| start-impl | 275,958 | 186,329 | −32.5% |
| merge-reviews | 180,922 | 92,198 | −49.0% |
| open-threads | 179,880 | 91,258 | −49.3% |
| extended-code-review | 210,326 | 125,627 | −40.3% |
| product-review | 184,370 | 100,649 | −45.4% |
| ux-review | 248,518 | 165,737 | −33.3% |
| conversion-review | 343,256 | 261,897 | −23.7% |
| redo-code-review | 207,485 | 130,001 | −37.3% |
| session-wrap-up | 199,193 | 145,063 | −27.2% |
| impl-verify | 211,918 | 192,112 | −9.3% |
| impl-guide | 224,012 | 207,060 | −7.6% |
| brain-memory | 40,650 | 40,305 | −0.8% |
| latest-changes-review | 51,406 | 60,147 | **+17.0%** |
| learn-project | 55,804 | 64,545 | **+15.7%** |
| kickstart | 45,546 | 54,372 | **+19.4%** |
| design-prototype | 47,185 | 56,042 | **+18.8%** |
| legal-review | 107,797 | 117,016 | **+8.6%** |
| vault-review | 55,480 | 64,973 | **+17.1%** |
| **Total** | **2,869,706** | **2,155,331** | **−24.9%** |

Every graph-touching skill shrank; the eleven that read the contract shrank
most, which is what Steps 3 and 4 were for. **Six skills grew, all by roughly
the same 8.7 KB**, and the reason is worth recording rather than explaining
away: Step 4 replaced prose those skills had *inlined* with citations of shared
references (`terminal-continuation.md` 9,536 B chief among them), and this
profile counts every cited file at full size. Their `SKILL.md` bytes fell; their
*profile* rose because a pointer counts the same as a copy here.

That is a real limit of the instrument, not a hidden regression: the profile
measures what a skill *may* read, and a skill that reads
`terminal-continuation.md` once at the end does not carry it at entry. The
number to trust for a graph skill is the contract split, which is unambiguous:
`references/lineage-v4.md` went 130,267 → 40,103 B, and its three companions are
read only on the paths that need them.

## Measurement 3 — reads

| Read | Baseline | Lean |
|---|---:|---:|
| Full `project-cases` | 479,563 B / 248 cases = 1,934 B per case | 19,254 B / 11 cases = 1,747 B per case |
| Census (`--summary`) | — (added in Step 1) | 966 B |
| `lint` wall-clock | — | 0.088 s |
| `project-cases` wall-clock | — | 0.054 s |
| `ingest-review` wall-clock | — | 0.14 s |

Per case the full projection is essentially unchanged (−10%); the ritual's cost
was always its *whole-graph* size, which is what Step 1's census addressed and
what the fresh root reset.

## Measurement 4 — `pending/` residue

**Zero files, zero bytes**, after a complete review → plan → implement → verify
cycle. Baseline carried ~780 files and ~9.9 MB of the same staging.

One qualification: this is true only because the cycle's first act was to
discover that staging inside the tree is what *blocks* the ingress (see below),
so the request was staged outside the repository. After IMPL-1 the directory is
git-ignored, so a future cycle's residue will accumulate on disk without dirtying
the tree, and nothing runs `gc` automatically. Residue is now invisible rather
than impossible.

## The three invariants, each forced once in the live run

| Invariant | Forced negative | Result |
|---|---|---|
| 1 — single-writer closure | `append` handed a perfectly-shaped `verification_recorded` event | `VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER`, exit 13, nothing appended. Positive control: `impl-verify-batch` set both cases `verified_resolved` in the same cycle |
| 2 — unadmitted-row lint | `lint` run with the implementation report registered but its findings table not yet admitted | `ARTIFACT_FINDINGS_UNADMITTED:art_lean_defect_repair_20260731` with all 6 rows located by artifact, `document_ref` and row number; still `complete`, as a warning. Cleared by `ingest-findings` |
| 3 — stale-head detection | (a) `ingest-review` with one untracked file present; (b) `attempt_started` stating the review's head after the integration moved past it | (a) `GIT_TREE_DIRTY:1`, exit 11, `appended: false`; (b) `STALE_CODE_HEAD:attempt`, exit 11 |

`lint` reported 20 events before and after all three refusals: each failed
closed, writing nothing. The codified versions in
`tests/test_lineage_lean_invariants.py` (13 tests) also pass.

**Invariant 3(a) was not a contrived probe.** It is how the cycle actually
began: following `references/review-ingress.md` literally produced that refusal,
because the recipe stages its request inside the tree the admission requires to
be clean. The invariant fired against the pipeline's own documented happy path.

## What the run found

The cycle's purpose was to exercise the lean system, and it did — by failing
twice on its own documented routes. Both are on the graph as cases:

1. **The review ingress refused itself** (`case_9e12a41ba2267f5108723c20`,
   `verified_resolved` this cycle). `.review-lineage/pending/` was never
   git-ignored after the cutover deleted the 555 files it used to track, so the
   staging step of every review producer's recipe made the tree dirty and the
   next line of the same recipe refused it.
2. **`/start-impl` names a tool that no longer exists**
   (`case_4a632e27cc17ad3637f7a549`, open). `start-impl/SKILL.md` calls
   `start-impl/tools/attempt_dispatch.py` "the only continued-flow route that
   opens `attempt_started`"; Step 2 deleted the file. Both attempts in this cycle
   were opened through the generic `append` writer, which the graph permits
   because `attempt_started` is an ordinary lifecycle event.

Four further defects were admitted from the implementation report
(`art_lean_defect_repair_20260731`) and one from the verification report: an
undocumented rule that a guide must carry its *source's* ref set, two survivals
of removed machinery in `references/start-impl-finalization.md`
(`integration_proof_*` and a `create_snapshot` paragraph), the unstated fact that
persisting a graph write moves the code head past the head that write recorded,
an unspecified ID convention, and a duplicated `## Continuation facts` heading in
`impl-verify`'s report template.

Nine cases remain open. They are the input for the next planning round, not part
of this step.

## Verdict against the Step 5 DoD

| DoD clause | Result |
|---|---|
| per-cycle lineage overhead ≤ 20% of baseline | **Met — 19.4%**, entirely from removing staging; event bodies grew 12% per event |
| the three invariants each demonstrated once in the live run | **Met** — one forced negative each, plus a positive control for closure |
| record entry bytes per skill | **Done** — −24.9% overall, with six pointer-driven increases stated rather than netted out |
| record bytes written per cycle | **Done** — 49,255 B in 20 events |
| record `pending/` residue | **Done** — zero, with the qualification above |
| record wall-clock | **Done** — every graph command under 0.15 s; the cycle's wall-clock is agent work, not ledger work |
