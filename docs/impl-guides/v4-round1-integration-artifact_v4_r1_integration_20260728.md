# Integration receipt — code review v4 remediation, Round 1

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_v4_plan_20260727_r2` @ `sha256:8383b315c34e645dc605f2a61c93d093850e323c8589b2e3ee414740e134336a`
- **Planning run:** `run_v4_planning_20260727_r2`
- **Integration run:** `run_v4_r1_integration_20260728`
- **Operation:** `cherry_pick`
- **Date:** 2026-07-28
- **Toolkit version:** 1.21.0

## Heads

- **Expected head set:** `repo_claude_skills`/`toolkit` @ `sha256:66f5ad57eb272cbe91a5e69cb4cd315198f5fa7a9a91ac5146d10209dd2fc184`
- **Result ref set:** `repo_claude_skills`/`toolkit` @ `sha256:25c0922cb49005162743147fa631791bc18c929714b0affe82c51ef90c583d7e`

Snapshot scope: `lineage/snapshot.py` `DEFAULT_EXCLUSIONS` unioned with
`docs/audits` and `docs/impl-guides`, which is this project's established review
scope. 138 in-scope entries at the result ref.

**One scope hazard this round created and this run had to clear by hand.**
`pyproject.toml` (IMPL-2) and the coverage configuration (IMPL-10) make the
repository generate `.coverage`, `.ruff_cache/` and `.mypy_cache/` inside the
audited tree. The merge added all three to `.gitignore`, but
`lineage/snapshot.py` states in its own module docstring that it does **not**
interpret `.gitignore` — so those paths would have entered the ref set and made
the recorded code head depend on when someone last ran the linter. They were
deleted before this snapshot was taken (verified: zero cache entries among the
138). The durable fix is not applied here, because changing `DEFAULT_EXCLUSIONS`
would make every ref set already on this ledger unreproducible; it is recorded
as a finding instead.

## Attached attempts

All seven are `work_state: implemented`, `evidence_state: unverified`, and all
seven opened at the same expected head, which is what makes one round-level
integration legal for them.

| Attempt | Cards | Cases | Result ref set | Latest progress evidence digest |
|---|---|---|---|---|
| `attempt_v4_a_shared_refs` | IMPL-1, IMPL-12 | 2 | `sha256:25c0922c…` | `sha256:34ca7a57f9c824863900a4ee585f94b4a529ce411a724198cc233f09bb5fa24f` |
| `attempt_v4_b_quality_gate` | IMPL-2, IMPL-10 | 2 | `sha256:25c0922c…` | `sha256:a5d5303563b3c767845c9f67b035a2141fd4dd39a794fd652f0e7be60c43da45` |
| `attempt_v4_c_node_tools` | IMPL-3, 4, 5, 14, 15 | 5 | `sha256:25c0922c…` | `sha256:c5c15f91d09e82c1b71a16a7110c5c61364ce23a7fdf291ddacf4ca4dab2147e` |
| `attempt_v4_d_contract_index` | IMPL-7, IMPL-16 | 2 | `sha256:25c0922c…` | `sha256:199af255d44a3f8fa22fcac961232b9cb3a371f75422c33d4dc5f28ba2dfaf7b` |
| `attempt_v4_e_license` | IMPL-9 | 1 | `sha256:25c0922c…` | `sha256:adbcc7c9e7b123295e20ac59c78df48b28c4b754f5d53a576e2911ad94b4d24b` |
| `attempt_v4_f_test_stdout` | IMPL-13 | 1 | `sha256:25c0922c…` | `sha256:7a571526a0a7b5b7c397851987e69d1b81d6c4fea4dd80bdadb2a8b68f755289` |
| `attempt_v4_g_claudemd_release` | IMPL-6, IMPL-8 | 2 | `sha256:25c0922c…` | `sha256:f9ad593af537a6d7081e3c0e3c750abb70f75603cab7341d8a62900b7cca423b` |

## Case scope

`case_ids` is the exact union of the seven attached attempts' case scopes —
**fifteen cases** — computed from the graph with `load_graph` *before* these
bytes were written, per `references/lineage-v4.md` > *So compute the union
first, then write the receipt*.

| # | Case | Card |
|---|---|---|
| 1 | `case_04a142f9e124f1ce592d90c0` | IMPL-3 |
| 2 | `case_09537015f6383f2b16d93551` | IMPL-10 |
| 3 | `case_1122c119a6d24c153dab0f24` | IMPL-1 |
| 4 | `case_313bed4d000ace0cdfd0fed5` | IMPL-5 |
| 5 | `case_37a67b42607e88c408380fef` | IMPL-7 |
| 6 | `case_499b2414f959ecb8e68c5f8c` | IMPL-6 |
| 7 | `case_4aa68fb19a7b523f10a925ec` | IMPL-2 |
| 8 | `case_50d66abd355ac13756d14412` | IMPL-12 |
| 9 | `case_7b5ea1ca058c5a202bb15e6b` | IMPL-13 |
| 10 | `case_7c88968d5c5def28bbfc6725` | IMPL-16 |
| 11 | `case_817f0e54deaf061ee2cca3ad` | IMPL-4 |
| 12 | `case_be52143cce277140a89eafed` | IMPL-14 |
| 13 | `case_c108fef233f55bab990a0279` | IMPL-15 |
| 14 | `case_eaf6f72478eaafcc763c6c62` | IMPL-9 |
| 15 | `case_f15396e732dd070b79e4029d` | IMPL-8 |

**Outstanding:** `case_a9d349f30749ddcfe980bf98` (IMPL-11) is deliberately not in
this integration. It is Round 2's single card, sequenced last because it
renumbers the line citations that Workstreams D and G own in Round 1.

## What moved the code

Seven parallel worktree agents, one per workstream, on a disjoint file-ownership
map. Every agent's commit was checked with `git merge-base --is-ancestor` against
the declared base before its pick; all seven passed. All seven were then applied
with `git cherry-pick` from their `impl-save/{letter}` tags, **with zero
conflicts**, in the order A, B, C, D, E, F, G:

| Agent | Commit | Files |
|---|---|---|
| A | `3fc2b8b` | 19 changed, +142 −17 |
| B | `a2909ff` | 16 changed, +412 −113 |
| C | `68a0c78` | 7 changed, +481 −13 |
| D | `77a18a2` | 1 changed, +74 −2 |
| E | `1693c59` | 2 changed, +25 |
| F | `3a70662` | 1 changed, +35 −4 |
| G | `0c0d279` | 3 changed, +230 −99 |

No worktree was lost and no fallback copy was used. All seven agents reported
arriving at `3281b649` — one commit behind the declared base `298218d0` — and
all seven recovered with `git merge --ff-only` before writing, which is the
expected-base block doing exactly the job it exists for.

The orchestrator then applied the cross-file work the ownership map made
impossible for the agent that needed it, **before** any attempt recorded
`implemented`, so no deferral attempt was required:

- `.gitignore` — `.ruff_cache/`, `.mypy_cache/`, `.coverage`, `*.egg-info/` (raised by B); `node_modules/` (raised by C)
- `CLAUDE.md` — the untrusted-content Key Conventions bullet, two Project Structure entries, the Current State reference list, and `9 shared files` → `11` (all raised by A, whose target file G owned)
- `session-wrap-up/SKILL.md` — the 500-line CLAUDE.md cap replaced by a citation of the new byte budget (raised by G, whose target file A owned). Without it the toolkit shipped two caps in two units and the non-binding one won.
- `start-impl/SKILL.md` — CLAUDE.md's overflow target is in snapshot scope on the same terms as CLAUDE.md (raised by G)

Round commit: `4264219`.

## Evidence at the result ref

Run by the orchestrator on the merged tree, not inherited from any agent report:

| Gate | Command | Result |
|---|---|---|
| tests | `python3 -m unittest discover -s tests -t .` | **354 tests, OK** |
| test stdout | `python3 -m unittest discover -s tests -t . 2>/dev/null` | **0 bytes** (was 2,825) |
| lint | `python3 -m ruff check .` | **All checks passed** |
| types | `python3 -m mypy` | **Success: no issues found in 11 source files** |
| coverage | `python3 -m coverage run -m unittest discover -s tests -t .` | `Ran 354 tests … OK`; branch **75.7%** total |
| symlinks | `[ -L {skill}/references ]` × 17 | **17/17 intact** |

Per-module branch coverage, the first ever measured on this package:
`__init__` 100.0 · `locator` 100.0 · `linter` 90.0 · `projection` 86.8 ·
`cli` 82.9 · `snapshot` 78.3 · `ingress` 77.6 · `resolver` 74.7 ·
`model` 74.6 · `legacy_bootstrap` 73.2 · `__main__` 0.0.

**The quality tier changed inside this round.** It was tier 1 when the round
opened — the absence of lint, types and coverage *was* finding 2 — and is tier 2
at this ref. No card outside Workstream B reported a coverage or mutation number,
which was the constraint the round ran under.

## Authority boundary

This receipt records that seven attempts were implemented and cherry-picked to
one head. It is **not** verification: every attempt is `evidence_state:
unverified`, no case outcome changed, and nothing here may be read as
`verified_resolved`. Only an `impl-verify` `verification_recorded` event can
close a case. Nothing is merged to any remote, pushed or deployed.
