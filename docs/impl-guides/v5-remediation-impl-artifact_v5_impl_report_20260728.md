# Implementation Report — Code review v5 remediation

# Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_v5_plan_20260728` at `sha256:8c12b17403eecdaeea8ed6a25e02ef97c42aad72a4e1c6dd5c133ba32c6b303d`; guide cases — all 16 named in the guide; outstanding after this run — **all 16** (implemented, unverified; only `/impl-verify` may close one)
- **Graph frontier:** `evt_v5_r2_integration` at `current_refs` `sha256:815b4afe30c572ee8ca897ac5819007c7d38afe8e08cccf3b0e9448ccce26168`
- **Attempts:** one entry per attempt, in the order they were opened:
  - **Attempt:** `attempt_v5_a_write_path`; cases `case_90ded47282637a0fc9000cb4`, `case_fc74fd0276d61a22b0baf5e2`, `case_8b8803ac6f63ef2cfee25bde`, `case_d1fa0471f47501c5e1be7fb8`; hypothesis `hyp_4d7f3832b238695d` (`sha256:4d7f3832b238695dbe271fb1f840c5b9cc4b0fb6b0a435b982e8d94a7d24ca97`); root cause `sha256:530645067c03328ffe7e124f15417e9dc7b016a5624bca58ec92f11c06d5c12b`
    **Base / expected / result refs:** `sha256:6f1a2a20…` / `sha256:6f1a2a20…` / `sha256:43a80ea5…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v5_b_exclusions`; cases `case_8649476f85e85e6bd722eb35`; hypothesis `hyp_21f11646581b90f8` (`sha256:21f11646581b90f8e0599f2c3d13ebda2036d54d6f66d7d72ffac30f01e2ad37`); root cause `sha256:2ac79d7cf6618ba6d72fae52437a1e4fb36fd99e5f7c04d3d6537a82e2d686f8`
    **Base / expected / result refs:** `sha256:6f1a2a20…` / `sha256:6f1a2a20…` / `sha256:43a80ea5…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v5_c_reference_guards`; cases `case_369f4aefa244ccb875e17e18`, `case_d4b857a4dd58641ef91438b5`; hypothesis `hyp_937acbfdfa6c3360` (`sha256:937acbfdfa6c336099fbe5c3eb861de50f1daa61553458ccc524019dd3764ad4`); root cause `sha256:2e367ebffbc9b8b0c9042ac40994772240356f846b328fe5825e2194230c6d1f`
    **Base / expected / result refs:** `sha256:6f1a2a20…` / `sha256:6f1a2a20…` / `sha256:43a80ea5…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v5_d_byte_budgets`; cases `case_5914e0e9bfbcdae01c0351c9`, `case_e62765376dd99d6fec794b3e`; hypothesis `hyp_2d67f943bf65c362` (`sha256:2d67f943bf65c36285c321ddb8f53143b67d74d770cdf7da63b20490472cc26b`); root cause `sha256:ab3366cacac67678bc8388fa15e7a00ef920015442e02bfee329b856c81ede12`
    **Base / expected / result refs:** `sha256:6f1a2a20…` / `sha256:6f1a2a20…` / `sha256:43a80ea5…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v5_e_coverage_gate`; cases `case_9e987f16332f253db77146b3`; hypothesis `hyp_d6d7be235549bed5` (`sha256:d6d7be235549bed54c30b4ad75707abab18b467197385d12141d734bce8cb4ad`); root cause `sha256:5dd06d621a03af61b71afd7f30b5a3f9be4fa20859176b006e023f172990c4e0`
    **Base / expected / result refs:** `sha256:6f1a2a20…` / `sha256:6f1a2a20…` / `sha256:43a80ea5…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v5_f_merge_match`; cases `case_8d66cd3c051904aa0f6b7fdf`; hypothesis `hyp_b5eab1ee5019577b` (`sha256:b5eab1ee5019577bfd77d90db987aae8dc8ce3175c955e5c4bac1df9ebfeb980`); root cause `sha256:2a0e8218662abc542a98a15ac4d8ba93f241fd92f89845ec75f9c7e658c91622`
    **Base / expected / result refs:** `sha256:6f1a2a20…` / `sha256:6f1a2a20…` / `sha256:43a80ea5…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v5_g_enumerations`; cases `case_65e5d1a4174a939a0f61f6b4`, `case_7320c2b3179dc25f9c0526eb`, `case_455dd908d327f9933de929f4`; hypothesis `hyp_6b4bc66ad6f2f407` (`sha256:6b4bc66ad6f2f40763543054be243acc1554a1b3d9cdf458aa0bd4ce86651b17`); root cause `sha256:7f2ffe8348267d11bc6c8e992d64ea416f5238512f9d8186ba4d4ed3b462119a`
    **Base / expected / result refs:** `sha256:6f1a2a20…` / `sha256:6f1a2a20…` / `sha256:43a80ea5…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v5_h_dump_artifact`; cases `case_544360841d535bf5075f8e5f`; hypothesis `hyp_ce9145339aca3644` (`sha256:ce9145339aca364446845981b7fd22d7d7f6ed8b16ae9a2733577b1f72c11053`); root cause `sha256:56ac3db43f18a207c4e0d1fb5dbda8036a05994bc7a9190ca0981de353b7cf57`
    **Base / expected / result refs:** `sha256:6f1a2a20…` / `sha256:6f1a2a20…` / `sha256:43a80ea5…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v5_i_function_length`; cases `case_a3cdecf0dc328dfdf46bfea2`; hypothesis `hyp_99e7ecf93b4b1d87` (`sha256:99e7ecf93b4b1d87c024835cbec531931171a74d607593f2ced41964278ed185`); root cause `sha256:bbefdc72522e0e108a433334da5071637f5c85e77a23835e46f5f2226c302d6e`
    **Base / expected / result refs:** `sha256:43a80ea5…` / `sha256:43a80ea5…` / `sha256:815b4afe…`
    **Work state:** implemented; **integration state:** cherry-picked
- **Integrations:** one entry per `integration_recorded` that bound an attempt, in the order they were appended:
  - **Integration:** `evt_v5_r1_integration`; operation `cherry_pick`
    **Heads:** `sha256:6f1a2a20…` → `sha256:43a80ea5…`
    **Attempts bound:** the eight round-1 attempts (A–H); **cases:** 15 — the exact union of those attempts' scopes
    **Integration proof:** `run_v5_r1_integration_20260728` / `artifact_v5_r1_integration_20260728` at `sha256:efa3a925b19db9dc02aa3bffd044e52774c7df9fc861f7461052bf4aad14bebc`
  - **Integration:** `evt_v5_r2_integration`; operation `cherry_pick`
    **Heads:** `sha256:43a80ea5…` → `sha256:815b4afe…`
    **Attempts bound:** `attempt_v5_i_function_length`; **cases:** `case_a3cdecf0dc328dfdf46bfea2` — the exact union of that attempt's scope
    **Integration proof:** `run_v5_r2_integration_20260728` / `artifact_v5_r2_integration_20260728` at `sha256:6c4932400dd6491e5d6316a27fbf60c313b55aa9fcbbf16d3cb8f0388b1d1d5e`
- **Movement records:** one entry per attemptless `manual_hotfix` this run appended:
  - **Movement:** `evt_v5_impl_movement`; **heads:** `sha256:756ac186…` → `sha256:6f1a2a20…`; `attempt_ids` and `case_ids` both empty
    **Reason:** the v5 audit's own mandatory post-report update to `CLAUDE.md` and `docs/pipeline-notes.md`, plus machine-local `.claude/settings.local.json`, arrived outside the pipeline; no repair claimed
    **Receipt:** `artifact_v5_impl_move_20260728` at `sha256:dd2286dcc77d94638916f3b73a140de527f502f50b76e755e731a2f76ef515ac`
- **Evidence/release boundary:** unverified; merged to local `main` but not pushed and not deployed; never infer live state.

## Semantic retrieval
- **Semantic summary:** All 16 findings of code review v5 implemented across nine attempts in two rounds, moving every deferred cross-record check in the lineage writer to the append that makes it authoritative (atomic genesis, write-time locator binding, a parent-chain clock check, the provenance refusal behind the public writer name) and applying to this toolkit the mechanisms it prescribes to others (an 88 KB `SKILL.md` budget that cut 148 KB across three skills, a `fail_under=73` coverage floor plus a diff-coverage gate, absence tests for both shared references); verified only by gates — 398 tests, ruff, mypy, coverage 76.5%, `install.sh`, graph lint — and merged to local `main`, not pushed, not deployed, with all 16 cases still `open`.
- **Delivery state:** implemented. This report is not `verified`, `merged` upstream, or `deployed`; the fresh verification belongs to `/impl-verify`.
- **Provenance:** guide `docs/impl-guides/v5-remediation-artifact_v5_plan_20260728.md@sha256:8c12b174…`; changes `30e962dfede5943df3c8eef5d365131c1c818cb9` (round 1) and `38ea3c9212159dd06c71532b5b8c6ab69302334a` (round 2); verification `python3 -m unittest discover -s tests -t .` → 398 OK, `python3 -m ruff check .` → clean, `python3 -m mypy` → clean (13 files), `coverage report` → 76.5% exit 0, `./install.sh` → exit 0 / 17 linked, `lineage-v4.py lint --root .` → complete.
- **Live/deployment boundary:** merged to local `main`, not pushed, not deployed.
- **Retrieval terms:** atomic graph genesis; write-time locator binding; parent-chain `recorded_at` check; `SKILL.md` byte budget; per-area references split; coverage `fail_under` and diff coverage; `Match` at the merge boundary; function-length seam

## Summary
- **Source guide:** `docs/impl-guides/v5-remediation-artifact_v5_plan_20260728.md`
- **Source report:** `docs/audits/code-review-v5-art_code_review_v5_20260728.md`
- **Toolkit version:** 1.23.0
- **Baseline tests:** 354
- **Final tests:** 398 (+44 new)
- **Branch coverage (changed files):** 76.5% total (was 75.7%), gated at `fail_under=73`
- **Mutation score (changed files):** N/A — this project is quality tier 2 and has no mutation tooling. 21 hand mutation probes were run instead, as individual card DoDs required
- **Total cards:** 16 | ✅ 16 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none merged beyond the guide's own workstream grouping. The shared-root-cause scan found the guide had already grouped every such pair — A's four write-path checks, C's two absence tests, D's two budgets, G's three enumerations — so no card was re-merged and no attempt scope changed.

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| 1 | Make graph genesis one transaction | ✅ | Not validation ordering (both prior dead ends): `init_ledger` released its locks on return and the receipt was a second transaction | shared mechanism | `lineage/model.py`, `lineage/ingress.py` | 6 | `init_ledger` keeps its signature; 6 call sites untouched |
| 2 | Bind the document locator with the bytes | ✅ | `register_finalized_artifact` verified bytes, never the `document_ref` revision | inline | `lineage/model.py` | 3 | Projection path deliberately left bare; all 34 historical artifacts still bind |
| 3 | Provenance refusal behind the public name | ✅ | `append_event` public in `__all__` carrying only the verification refusal | inline | `lineage/__init__.py`, `lineage/model.py` | 1 | AST containment test; `verification_recorded` keeps its own published error string |
| 4 | Guard `DEFAULT_EXCLUSIONS` against narrowing | ✅ | **Defect absent** — the case was open because the working code arrived by an attemptless movement record | inline (tests only) | none (tests only) | 11 | No production change required; the guard is the durable work |
| 5 | Reject `recorded_at` before parents | ✅ | `seal_event` checked RFC3339 shape only, though parents were already loaded | inline | `lineage/model.py` | 4 | Write-time only; the three historical inversions still project |
| 6 | Absence tests for both shared references | ✅ | Both verified by hand once, nothing asserts them after | shared mechanism | `tests/test_shared_reference_integrity.py` | 4 | Containment only; no literal skill count |
| 7 | Bind the function-length half | ✅ | A DoD bound one of two measurements a finding named | shared mechanism | `lineage/ingress.py`, `lineage/cli.py`, `lineage/projection_handlers.py` | 0 | 4 → 1 functions ≥150; purity byte-identical |
| 8 | `SKILL.md` byte budget + split three skills | ✅ | Budget stated only for the artifact the toolkit *called* its largest cost | shared mechanism | `references/skill-byte-budget.md` + 15 area files + 3 `SKILL.md` | 0 | 665,211 → 516,872 bytes; heading set-difference zero |
| 9 | Coverage floor + diff coverage | ✅ | Threshold deferred for want of a measurement; the deferral outlived its reason | inline | `pyproject.toml`, `.github/workflows/tests.yml` | 0 | Stdlib-only diff coverage; no new dependency |
| 10 | Calibrate the `CLAUDE.md` cap | ✅ | The cap had no growth allowance, so the maintaining process breached it each cycle | inline | `references/claude-md-template.md`, `references/post-report-apply.md` | 0 | Hard cap unchanged; 36,000 target + 4,000 allowance + spill-by-default |
| 11 | Carry `Match` through the merge boundary | ✅ | Row schema written from what a reader needs, not what producers emit | inline+warning | `merge-reviews/SKILL.md` | 6 | Card named 1 site; 4 existed |
| 12 | Verify inner `references` symlinks | ✅ | `install.sh` iterated the dirs but never checked the link | inline | `install.sh`, `tests/test_shared_reference_integrity.py` | 1 | Skips in a `core.symlinks=false` checkout, proven not to mask a real defect |
| 13 | Derive `### Who runs this` | ✅ | The paragraph enumerated without stating the rule that produced it | shared mechanism | `references/lineage-v4.md`, `tests/test_lineage_v4_routing_contract.py` | 4 | Partition assertion, expected set from the filesystem |
| 14 | Stop counting `lineage/` modules by hand | ✅ | Sentence was right only by a recent hand-edit; nothing caught the next module | inline | `CLAUDE.md`, `tests/test_claude_md_enumerations.py` | 3 | Text already correct — the check is the work |
| 15 | Re-derive Known Issues from the graph | ✅ | Sections produced by reading, with no procedure to re-produce them | inline | `CLAUDE.md` | 3 | Text already correct; step + command written down |
| 16 | Quarantine a timed-out frame dump | ✅ | The timeout bounds the child, not its output file | inline | `design-prototype/tools/dump-frames.js` | 0 | Root cause traced to `dump-dom.js`'s truncating write |

Fix level: inline (1 occ.) | inline+warning (2 occ.) | shared mechanism (3+ occ.)

## Architectural changes

- **The ledger writer now runs every cross-record check at the append that makes it authoritative.** Four separate deferrals closed together: genesis is one journaled batch under both locks (`_initialize_ledger`, `init_ledger_with_receipt`); `register_finalized_artifact` binds the locator beside the digest; `_append_event` compares `recorded_at` against the maximum parent; and `append_lifecycle_event` is the only public writer. The projection path was deliberately left untouched in all four — binding or checking there would retro-validate history.
- **A byte-budget mechanism for skills, mirroring the one that already worked for `CLAUDE.md`:** a cap stated in bytes with a written derivation, plus a named overflow target. Per-area content moves to top-level `references/` as `{skill}-areas-{NN}-{NN}.md`; the area index stays in `SKILL.md` so an invocation with no area argument still knows what exists.
- **Two new quality gates**, both tier 2: a package-wide `fail_under` and a changed-lines diff-coverage step, the second deliberately separate so a coverage-tool failure cannot read as a test failure.
- **Derivation replaces enumeration in three places.** Where a list describes something that changes every round, the list now carries a criterion and a test that re-derives it from the filesystem.

## Warnings

- **`cli.parser` grew 191 → 209 lines** while staying whole. Recording the stays-whole justification in a docstring costs lines, and the DoD binds it to "under the threshold **or** a written justification". It is now the only function ≥150 lines in `lineage/`, and it is the justified one — but it is growth, and a future round should not read the single remaining entry as noise.
- **`resolver._resolve_verify` is 146 lines**, the closest function to the threshold and in a file no workstream owned this round. Nothing is wrong with it; it is simply the next one to cross.
- **`CLAUDE.md` needed three separate spills in one run** to stay under its cap, even with IMPL-10's new allowance. It closed at 39,979 of 40,000 — 21 bytes. The allowance addressed per-round growth; it did not address a round that lands sixteen cards at once.

## CLAUDE.md Changes Made

- Tech Stack: diff coverage named in the quality-gate line.
- Project Structure: `skill-byte-budget.md` added to the `references/` block.
- Key Conventions → Writing Skills: the `SKILL.md` budget rule and its overflow shape.
- Current State: shared-reference list 11 → 12; coverage 75.7% → 76.5% with its gate; the `design-prototype` format bullet reduced to a pointer, its detail spilled to `docs/pipeline-notes.md`.
- Critical Paths: shared-references pattern 11 → 12 files.
- Gotchas: the silent-symlink entry rewritten around the new `install.sh` check and the worktree-skip behaviour, with its history spilled to `docs/pipeline-notes.md`.
- Known Issues: a preamble sentence recording that all 16 cases were implemented in 1.23.0 and remain `open`, with a link to the round receipts; the IMPL-7 bullet's stale figures replaced; `case_373ae0f84de280040b83386e` marked `verified_resolved` where it was cited as a live contrast.
- Versioning/pipeline-notes index counts corrected for the two new spilled entries.

**No case was removed and no outcome was changed.** Every item addressed by an implemented card stays active and unverified, per the rule that only an `impl-verify` graph event may close one.

## Deviations from plan

- **IMPL-4 made no production change.** The card anticipated this and authorized it; `_normalise_exclusions` was already incapable of narrowing. The attempt's value is the guard, not a diff.
- **IMPL-3 kept `VERIFICATION_EVENT_REQUIRES_IMPL_VERIFY_WRITER`** for `verification_recorded` rather than the `PROVENANCE_EVENT_REQUIRES_DEDICATED_WRITER:<type>:<command>` form the DoD listed. The existing string predates the boundary, is part of the published CLI contract, and three existing assertions pin it. The code was trusted over the card, as the guide instructs; the other seven types answer in the named form.
- **Workstream A edited `tests/test_lineage_v4_merge.py`, which workstream F owned.** Dropping `append_event` from `__all__` broke that file's import, so the alternative was shipping a red commit. The two edits touched different regions and cherry-picked cleanly. Recorded as finding 7 below.
- **Two DoD items naming `lineage-v4.py lint --root .` were executed by the orchestrator**, not the agents, because the ledger in a worktree is a stale copy. Both passed. Recorded as finding 6.
- **IMPL-8's `./install.sh` resolution check was deferred to the main tree** for the same reason, and passed there: 17/17 symlinks resolving, all 15 new area files reachable through them.

## Failed / skipped cards

None. All 16 cards were implemented and integrated.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Process defect | ⚠️ medium | `lineage/ingress.py` `ingest_review`, `lineage/model.py` `_require_recorded_at_not_before_parents` | This ledger's `recorded_at` values are local wall-clock (CEST) labelled `Z` — the head carried `10:05:01Z` when true UTC was `08:05Z`. `seal_event` defaults to `utc_now()`, so after IMPL-5 every append is refused until wall-clock UTC passes the head's stamp; measured 1h26m at the time of the change. Commands taking a whole `--event` document can restate `recorded_at` as the parent's value, but `ingest-review` builds its own event and has **no such field**, so it is the one command with no escape. A root review on this repository is unrunnable during that window. | Either normalize existing stamps at read time when comparing, or give `ingest-review` an explicit `recorded_at` the caller can set, or refuse the append with an error that names the skew and the wait. Do not silently widen the comparison. |
| 2 | Process defect | ⚠️ medium | `.review-lineage/pending/`, `references/lineage-v4.md` `### Artifact finalization order` | The v5 review's snapshot manifest was never persisted, so its recorded head `sha256:756ac186…` cannot be re-derived. Every other run in this repository wrote its manifest to `.review-lineage/pending/`; nothing requires it. This run tried four reconstructions of that ref and matched none, so "what exactly did the head describe" is permanently unanswerable for that audit. | Require the snapshot manifest to be persisted beside the run that produced it, and name the path in the finalization order — the manifest is the only thing that makes a content-addressed head auditable. |
| 3 | Process defect | ⚠️ medium | `lineage/snapshot.py` `DEFAULT_EXCLUSIONS`, `references/lineage-v4.md` | Nothing states which exclusion set a run's snapshot uses. The v5 planning run used the defaults only; the root review, the v4 audit, the v4 plan and the v4 movement all used defaults plus `docs/audits` and `docs/impl-guides`. `/start-impl` had to choose one with no rule to cite, and the choice decides whether a run's own report and receipts invalidate the head it just recorded. The guide's own handoff table flagged this for `/impl-guide`; it is equally unstated for `/start-impl`. | State the exclusion set as part of the project's recorded convention — ideally on the repository event, so every later snapshot derives it rather than each skill re-deciding. |
| 4 | Process defect | ⚠️ medium | `lineage/snapshot.py` `DEFAULT_EXCLUSIONS` | `.claude/settings.local.json` is inside the audited tree. It is gitignored globally, is machine-local, and is written by the agent harness when permissions change — so a permission grant during a run silently moves the recorded code head. It was one of exactly three entries separating this run's tree from committed `HEAD`. | Add `.claude/settings.local.json` to the exclusions for new ref sets, or move machine-local state outside `.claude/`. Note `DEFAULT_EXCLUSIONS` is an input to every historical ref set, so changing the constant makes old refs unreproducible — this needs the same care as any ref-set change. |
| 5 | Process defect | ⚠️ medium | `CLAUDE.md` Gotchas, `.github/workflows/tests.yml` | Running the project's own documented quality gates poisons the next snapshot: `ruff` and `mypy` write `.ruff_cache/` and `.mypy_cache/` into the audited tree, which the snapshot walks because it deliberately ignores `.gitignore`. This run hit it live — the tree digest moved after a routine lint and returned to the exact prior value once the caches were deleted. IMPL-9 redirected the caches **in CI only**; a local invocation of the documented command still does it. | Publish the gate commands with their cache redirection already applied (`COVERAGE_FILE`, `--cache-dir`) in `CLAUDE.md`'s Environment & Setup, so the documented command is the safe one. |
| 6 | Process defect | ⚠️ medium | `start-impl/SKILL.md` `### The ledger in the agent briefing` | A DoD item may name a graph command an agent is forbidden to run. IMPL-2 and IMPL-5 both required `lineage-v4.py lint --root .`; the ledger block correctly forbids it, since a worktree's `.review-lineage/` is absent or stale. Both agents built in-process equivalents and deferred the real check, which worked only because the orchestrator was told to expect it. Nothing in the skill or in `/impl-guide` prevents a card from stating an unrunnable DoD item. | Have `/impl-guide` mark any DoD item requiring live-graph state as orchestrator-owned when it writes the card, and have `/start-impl` collect those explicitly rather than relying on each agent to notice and report. |
| 7 | Process defect | ⚠️ medium | `start-impl/SKILL.md` exclusive file ownership, `docs/impl-guides/v5-remediation-artifact_v5_plan_20260728.md` file-ownership map | Exclusive file ownership has no rule for a change that makes another workstream's file stop compiling. Workstream A dropped `append_event` from `lineage/__init__.py`'s `__all__`, which broke the import in `tests/test_lineage_v4_merge.py` — owned by workstream F. A's only options were to edit a file it did not own or to ship a commit whose suite could not import. It edited, flagged it, and the two regions merged cleanly, but the ownership model gave no sanctioned route. | Add a rule: a change that breaks another owner's file is reported as a required edit *and* applied, with the collision named in the workstream report so the merge can re-check it. The current "report, do not edit" rule assumes the reporting workstream can still be green, which an API removal makes false. |
| 8 | Missing guard | ⚠️ medium | `design-prototype/tools/generate-fig.js:366-408` | The defect IMPL-16 fixed exists at a second site the card did not name. `generate-fig.js` calls `fs.rmSync(outFig, {force: true})` to delete any prior `.fig` and then runs `zip` straight at the final path, with no temp-and-rename and no timeout wrapper. An interruption mid-`zip` leaves a corrupt `.fig` at the final path with the previous good copy already gone — strictly worse than the `job.out` case, which at least left the old file. | Apply the same temp-then-rename shape around the `zip` step. Found by the IMPL-16 agent and correctly left out of scope. |
| 9 | Test defect | ⚠️ medium | `tests/test_lineage_v4_cli_flags.py` | A fixture registered an artifact whose `document_ref` used the **project** key at a revision no ref set admitted. It passed only because the defect IMPL-2 fixed allowed it — the test encoded the bug as expected behaviour. Workstream A found and rewrote it while implementing IMPL-2, and found two identical fixtures in its own file. | Worth a scan: a fixture that only passes because of an open defect will fail the moment that defect is fixed, and reads as a regression caused by the fix. |
| 10 | Harness defect | 💡 low | `start-impl/SKILL.md` `### The expected base in the agent briefing` | Every one of the nine worktree agents in this run was created at a stale base — all eight of round 1 at `3281b64`, and round 2's at the round-1 base rather than the round-2 base. 9/9, not the 5/6 previously recorded. All nine detected it from the expected-base block and fast-forwarded non-destructively, so no work was lost; the block is doing all of the work here, and an agent prompt that omitted it would silently produce commits against a tree that no longer exists. | Keep the block mandatory, and record that the stale-base rate is 100% rather than occasional — the current text describes it as something that happens, which understates it. |
| 11 | Test defect | 💡 low | `tests/` | One intermittent test error was observed at baseline, in the first of seven runs, while the suite ran concurrently with `ruff` and `mypy` (106s vs a normal 16s). It never reproduced — six later runs, including two deliberately run concurrently with both linters, were green — and its identity is unrecoverable because only `unittest`'s summary line was captured. | Capture full output on every baseline run rather than the tail, so a one-in-seven flake is identifiable the first time it appears rather than after it recurs. |
| 12 | Process defect | 💡 low | `lineage/projection.py`, `CLAUDE.md` Known Issues | IMPL-15's DoD requires verifying that every item under *Not graph cases* matches no case, and names listing all case IDs as the honest check. But `project-cases` returns only `artifact_id`, `observation_id`, `ref_set`, `run_id` and `status` for an observation — **no problem or location text** — so a subject cannot be matched against a case through the graph's only sanctioned read path. The check is satisfiable only by reading the source reports. | Either return the observation's problem/location in `project-cases`, or restate that half of the check against the source artifacts, which is what it actually requires. |

## Suggested Memory Updates

Nothing personal was discovered this run that is not already recorded. The
existing `feedback_question_defaults` memory was load-bearing three times over —
the `SKILL.md` cap, the `CLAUDE.md` allowance and `fail_under` were each argued
from measurements rather than picked — and `feedback_iterative_caution` matched
IMPL-4's honest "no production change required" outcome. Both are accurate as
written and need no edit.

## Follow-up
- Run `/impl-verify` with this guide, all nine attempt IDs, the 16 case IDs and the verified ref `sha256:815b4afe…` to check DoD compliance. It is the only skill that may turn a passing verification into `verified_resolved`.
- Run `/redo-code-review` after verification — this was a large round (16 cards, 9 attempts, two integrations) and a delta audit would measure progress against `art_code_review_v5_20260728`.
- The 12 findings above need a review to observe them before `/impl-guide` can plan them; findings 1, 3 and 5 are the ones that cost this run the most time.
