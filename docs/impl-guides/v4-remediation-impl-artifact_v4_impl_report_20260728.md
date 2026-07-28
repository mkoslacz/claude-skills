# Implementation Report — Code review v4 remediation (revision 2)

# Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_v4_plan_20260727_r2` @ `sha256:8383b315c34e645dc605f2a61c93d093850e323c8589b2e3ee414740e134336a`, produced by `run_v4_planning_20260727_r2`; guide cases — all 16; outstanding after this run — **none unattempted**; **all 16 remain `implemented` / `unverified`, none closed**
- **Graph frontier:** `evt_v4_r2_integration` (lint `complete`, 0 errors, 0 warnings, 24 attempts on the ledger)
- **Attempts:** eight, in the order they were opened:
  - **Attempt:** `attempt_v4_a_shared_refs`; cases `case_1122c119a6d24c153dab0f24`, `case_50d66abd355ac13756d14412`; hypothesis `hyp_8c73ec06622ace56` (`sha256:8c73ec06622ace56e2df51de7201eb1f3bfe2dbeb299ef2f6651a1bd7db198d8`); root cause `sha256:d272a8bda8335b5404a8250a5759659bea7e831dd260e20a52dafc49e122f759`
    **Base / expected / result refs:** all three `sha256:66f5ad57…dd2fc184`; result `sha256:25c0922c…0c583d7e`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v4_b_quality_gate`; cases `case_4aa68fb19a7b523f10a925ec`, `case_09537015f6383f2b16d93551`; hypothesis `hyp_d68c9fdc57af7f01` (`sha256:d68c9fdc57af7f01954fac6cb8c88617558b71c4cc7f0b627288a92d2f8a4b69`); root cause `sha256:1a2700d734b88b6fe604220d5004499cf1460b6aad795053a27500a7ddee14a8`
    **Base / expected / result refs:** all three `sha256:66f5ad57…dd2fc184`; result `sha256:25c0922c…0c583d7e`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v4_c_node_tools`; cases `case_04a142f9e124f1ce592d90c0`, `case_817f0e54deaf061ee2cca3ad`, `case_313bed4d000ace0cdfd0fed5`, `case_be52143cce277140a89eafed`, `case_c108fef233f55bab990a0279`; hypothesis `hyp_f1cefc4e00d5dd6a` (`sha256:f1cefc4e00d5dd6ad2e1472dbfc8cfc3b2d8d82480134016788651adc105538e`); root cause `sha256:cb6fecd7826c39e0757b727567dc606dfd2cd6e7c51fbef00db4bc0c67a0d01e`
    **Base / expected / result refs:** all three `sha256:66f5ad57…dd2fc184`; result `sha256:25c0922c…0c583d7e`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v4_d_contract_index`; cases `case_37a67b42607e88c408380fef`, `case_7c88968d5c5def28bbfc6725`; hypothesis `hyp_1a7725230a6bb73d` (`sha256:1a7725230a6bb73d78c6f0471d62ec8c5c9f2c73d2207835cd08c921a1846e51`); root cause `sha256:95a514df2fe23b119211947660cf46c3cf3f310ef03061f5bedc7f4e6d0693cf`
    **Base / expected / result refs:** all three `sha256:66f5ad57…dd2fc184`; result `sha256:25c0922c…0c583d7e`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v4_e_license`; cases `case_eaf6f72478eaafcc763c6c62`; hypothesis `hyp_156a9e04621e5602` (`sha256:156a9e04621e56028eb5dea09347f9824f2f238329c3c46ebfcd1b1603b039bf`); root cause `sha256:71be9637ccdfeb43f5a5c4d9453cd4e352d194ead447639d0581e16220d9b00f`
    **Base / expected / result refs:** all three `sha256:66f5ad57…dd2fc184`; result `sha256:25c0922c…0c583d7e`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v4_f_test_stdout`; cases `case_7b5ea1ca058c5a202bb15e6b`; hypothesis `hyp_6ebdfbef44c8854b` (`sha256:6ebdfbef44c8854be53ed07162630c79ac0120c9ec52531bf04d42838c26f9cc`); root cause `sha256:0d2debc4ea2c694314fde4a8f850b2752e96ea9986a0fcfc125eddb778f5ca08`
    **Base / expected / result refs:** all three `sha256:66f5ad57…dd2fc184`; result `sha256:25c0922c…0c583d7e`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v4_g_claudemd_release`; cases `case_499b2414f959ecb8e68c5f8c`, `case_f15396e732dd070b79e4029d`; hypothesis `hyp_88456dfd8fa9fa0e` (`sha256:88456dfd8fa9fa0ee1c57f59b175df847dd6d7ba16dbde2b3123b082181a718e`); root cause `sha256:da8a1a0baf0252a57ad8b6c7e42912d8ee22fb552e4087e47fb971971d17e93a`
    **Base / expected / result refs:** all three `sha256:66f5ad57…dd2fc184`; result `sha256:25c0922c…0c583d7e`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `attempt_v4_h_model_split`; cases `case_a9d349f30749ddcfe980bf98`; hypothesis `hyp_d80a04234bae4245` (`sha256:d80a04234bae4245521441b618e9f9794855a3309c0832abb81d8973a572b7df`); root cause `sha256:981b1a88b09e677ea46279d72660c219c8595e8cf06a966df6f3462386116f65`
    **Base / expected / result refs:** all three `sha256:25c0922c…0c583d7e`; result `sha256:10a57318…7049338`
    **Work state:** implemented; **integration state:** cherry-picked
- **Integrations:** two, in the order they were appended:
  - **Integration:** `evt_v4_r1_integration`; operation `cherry_pick`
    **Heads:** `sha256:66f5ad57eb272cbe91a5e69cb4cd315198f5fa7a9a91ac5146d10209dd2fc184` → `sha256:25c0922cb49005162743147fa631791bc18c929714b0affe82c51ef90c583d7e`
    **Attempts bound:** `attempt_v4_a_shared_refs`, `attempt_v4_b_quality_gate`, `attempt_v4_c_node_tools`, `attempt_v4_d_contract_index`, `attempt_v4_e_license`, `attempt_v4_f_test_stdout`, `attempt_v4_g_claudemd_release`; **cases:** the exact union of those seven scopes — 15 cases
    **Integration proof:** `run_v4_r1_integration_20260728` / `artifact_v4_r1_integration_20260728` at `sha256:94642860463d77846be805757dc41b1a6bf9d2a7bfa86c0aaed399c086c8e5f3`
  - **Integration:** `evt_v4_r2_integration`; operation `cherry_pick`
    **Heads:** `sha256:25c0922cb49005162743147fa631791bc18c929714b0affe82c51ef90c583d7e` → `sha256:10a57318af1cec7d48f019b26396b9230dbbdb758ae74d62ec7a2b5c87049338`
    **Attempts bound:** `attempt_v4_h_model_split`; **cases:** `case_a9d349f30749ddcfe980bf98` — the exact union of that one scope
    **Integration proof:** `run_v4_r2_integration_20260728` / `artifact_v4_r2_integration_20260728` at `sha256:b8340ae1b1e58ee820a7d9230e2c93f4857f87733ef0c175e4d889e475490c72`
- **Movement records:** none. The tree matched the expected code head exactly at preflight, and both rounds' writes landed inside their own round commits — the last round's mandatory writes deliberately ahead of its commit, so no post-hoc movement was created.
- **Evidence/release boundary:** unverified; merged to local `main` but **not pushed and not deployed** — `git rev-list --left-right --count origin/main...main` was not run because no push was attempted; never infer live state.

## Semantic retrieval
- **Semantic summary:** All 16 findings of the v4 code review were implemented across two rounds and eight attempts — the repository gained its first automated quality gate (CI, ruff, mypy, 75.7% branch coverage), a shared untrusted-content boundary cited by 16 skills, an MIT licence with 20 annotated release tags, hardened Node export tooling, a curated CLAUDE.md under a byte cap, and a three-layer split of `lineage/model.py` — verified by 354 unmodified tests plus clean lint and type checks at the final ref, and merged to local `main` only, with every case still `unverified` because closure belongs to `/impl-verify`.
- **Delivery state:** implemented. This report is not `verified`, `merged` upstream, or `deployed`; the fresh verification result belongs to `/impl-verify`.
- **Provenance:** guide `docs/impl-guides/v4-audit-artifact_v4_plan_20260727_r2.md`@`sha256:8383b315…e134336a`; changes commits `4264219` (round 1) and `1864e06` (round 2), tagged `v1.22.0`; verification `python3 -m unittest discover -s tests -t .` → 354 OK, `python3 -m ruff check .` → All checks passed, `python3 -m mypy` → Success in 13 source files, `python3 -m coverage report` → 75.7% branch.
- **Live/deployment boundary:** merged to local `main`, not pushed, not deployed.
- **Retrieval terms:** first automated quality gate for a stdlib-only Python package, untrusted-content boundary cited across skills, `execFileSync` replacing interpolated shell, CLAUDE.md byte budget instead of a line cap, three-layer split of a projection seam, annotated release tags recovered from `version.txt` history, snapshot scope versus gitignored tool caches

## Summary
- **Source guide:** `docs/impl-guides/v4-audit-artifact_v4_plan_20260727_r2.md`
- **Source report:** `docs/audits/code-review-report-v4.md`
- **Toolkit version:** 1.22.0
- **Baseline tests:** 354 (OK, 14.4 s)
- **Final tests:** 354 (+0 new — every card's test scenario was `none` or `n/a`; the existing suite is the specification, and IMPL-11 required it unmodified)
- **Branch coverage (changed files):** 75.7% total, measured for the first time in this project's history; identical before and after the Round 2 refactor, including missed statements (812)
- **Mutation score (changed files):** N/A — no mutation tooling exists (tier 2). Six hand mutation probes were run instead; see *Verification beyond the suite*.
- **Total cards:** 16 | ✅ 16 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none merged into one card, but three workstreams grouped cards that share a root cause and fixed them once — A (both cards are "a shared rule was never given a `references/` file"), B (both are "the prescribed tier was never installed"), C (all five are "the first JavaScript in a Python repo inherited none of its discipline")

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| 1 | Untrusted-content boundary | ✅ | A rule every skill must follow had no `references/` file, so it was written nowhere | shared mechanism (16 sites) | `references/untrusted-content.md` + 16 `SKILL.md` | 0 | Criterion derived, not copied: *does this skill read content neither the operator nor this session authored?* `kickstart` excluded — it reads only operator input. Report named 4 sites; there were 16 |
| 2 | Tier-1 gate — CI, lint, types | ✅ | The repo prescribed a tiered quality loop to every project it audits and installed none of it | shared mechanism | `pyproject.toml`, `.github/workflows/tests.yml`, 8 source files | 0 | Lint scope widened past the card to the whole tree; surfaced 6 real findings in a file no card named |
| 3 | Remove the shell from `generate-fig.js` | ✅ | Commands were built as strings, so manifest values were parsed as syntax | shared mechanism (3 occ.) | `design-prototype/tools/generate-fig.js` | 0 | One `execFileSync` helper; injection demonstrated executing before the fix and failing after |
| 4 | Bound the frame-render child | ✅ | `runOne` resolved only on `close`, so a hung child never settled | inline | `design-prototype/tools/dump-frames.js` | 0 | 90 s, derived from `dump-dom.js`'s own 60 s bound plus headroom; overridable two ways |
| 5 | Declare the Node tools' deps | ✅ | No `package.json` anywhere in the repository | inline | `design-prototype/tools/package.json` (new), lockfile, `README.md` | 0 | Original versions unrecoverable and **not invented** — pinned to resolved current releases with the reasoning recorded in the manifest |
| 6 | CLAUDE.md under its own budget | ✅ | Appended to rather than curated, under a line cap that cannot bind a 200-char-per-line file | inline + new overflow target | `CLAUDE.md`, `references/claude-md-template.md`, `docs/pipeline-notes.md` (new) | 0 | 62,972 → 39,906 bytes; fact set proved unchanged by set-difference |
| 7 | Section index for the contract | ✅ | 1,291 lines grew without a map; ten skills load all of it to reach one heading | inline | `references/lineage-v4.md` | 0 | All 28 headings indexed; mechanical body-vs-index diff clean. Card's heading counts (13/~14) were wrong — actual 12/16 |
| 8 | Versioning section + release tags | ✅ | `CLAUDE.md` claimed a `## Versioning` section that did not exist, so the tagging step had no home | inline | `CLAUDE.md`, git tags | 0 | 19 annotated tags created (20 with `v1.22.0`); six versions documented as changelog-only. Card's premise about 1.19–1.21 was falsified and corrected |
| 9 | Add a LICENSE | ✅ | Published as a personal toolkit without the file that grants reuse | inline | `LICENSE` (new), `README.md` | 0 | Canonical MIT fetched live and diffed, not reproduced from memory — exactly one line differs |
| 10 | Branch coverage on `lineage/` | ✅ | 12,150 test lines against 7,536 source lines produced no objective signal | inline | `pyproject.toml`, `.github/workflows/tests.yml` | 0 | 75.7%; deliberately no `fail_under`, so a threshold can be chosen from data |
| 11 | Split the projection seam | ✅ | One 2,938-line module held envelope, CAS, writers and all 20 projection handlers | shared mechanism (3 layers) | `lineage/model.py`, `cli.py`, `projection_handlers.py` (new), `schema.py` (new), 5 doc files | 0 | Pure refactor: 354 in, 354 out, **no test edited**, CLI JSON byte-identical. Mixin was forced by tests, not chosen |
| 12 | Extract version-display | ✅ | Same absent `references/` file; the instruction was written 17 times and drifted into 5 variants | shared mechanism (17 sites) | `references/version-display.md` (new) + all 17 `SKILL.md` | 0 | Five variants reconciled deliberately; the three one-offs' distinct content preserved as per-skill clauses |
| 13 | Capture stdout in projection tests | ✅ | `main` prints for an operator, and three tests call it in-process | shared mechanism (within one file) | `tests/test_lineage_v4_projection.py` | 0 (2 changed) | 2,825 → **0** bytes. Whole `tests/` tree swept: 13 further `main([` sites already captured |
| 14 | Read eight bytes, not the file | ✅ | `readFileSync` has no `length` option; the one passed was silently ignored | inline | `design-prototype/tools/generate-fig.js` | 0 | 5,242,880 → 8 bytes on a 5 MiB donor; descriptor closure measured against a leaking control |
| 15 | Make the `sips` fallback speak | ✅ | An empty `catch` swallowed a missing macOS-only binary and a real bug identically | inline (4 occ., not 1) | `design-prototype/tools/generate-fig.js`, `decode.js`, `render.js`, `README.md` | 0 | The report's "only empty catch in the repository" was false — four in `tools/` alone |
| 16 | Stop the stale four-skill list | ✅ | The file described a smaller version of itself | inline | `references/lineage-v4.md` | 0 | Replaced with a category so it cannot go stale again |

Fix level: inline (1 occ.) | inline+warning (2 occ.) | shared mechanism (3+ occ.)

## Architectural changes

**`lineage/` became eight modules in three strictly downward layers.** `schema.py`
(closed vocabularies, error types, validators) sits below
`projection_handlers.py` (the twenty `_apply_*` handlers, mixed into `Graph`),
which sits below `model.py` (envelope, CAS, writers). The third module was not in
the card's scope and was forced by it: the handlers need 25 names `model.py`
defines and `model.py` needs the handlers back, and the card's own edge case
forbids resolving that with a deferred in-function import. `model.py` re-exports
the whole `schema` vocabulary through `__all__`, so `from lineage.model import …`
remains the single import site across the package and the suite.

**The `Graph` mixin was forced, not preferred.** The card offered free functions
as the cleaner option. `tests/test_lineage_v4_case_kind_and_head_carry.py` calls
`graph._apply_case_opened(...)` and `graph._apply_observed_movement(...)`
directly, and the same card forbids editing a test — so the mixin was the only
legal shape. mypy is satisfied by a `TYPE_CHECKING` block declaring what the
mixin needs of its host, rather than by a `type: ignore`.

**`cli.main` became dispatch.** One `run_*` handler per subcommand, `main` down
to 19 lines from 224. `cli.parser` at 191 lines was deliberately left whole: it
is a flat declarative registration block with no branching, and splitting it
would trade one greppable list for four indirections plus a new way to silently
unregister a subcommand.

**Two shared `references/` files replaced inlined prose.** This repository had
already measured the cost of inlining — `post-report-apply.md`, cited by eight
skills, has one version, while the version-display paragraph copied into 17 files
had five. Both new rules are cited, never inlined.

**The first automated quality gate.** Tier 1 and tier 2 now run in CI on push and
pull request. The project moved from tier 1 to tier 2 *inside this run*, which is
why no card outside Workstream B was permitted to report a coverage number.

## Warnings

- **`cli.parser` at 191 lines, `_apply_artifact` at 160, `_apply_verification` at
  156, `_apply_review_merged` at 142.** Four functions still exceed the 150-line
  neighbourhood the source report flagged; all four moved intact and no DoD point
  covers them. Watch for a fifth.
- **`lineage/__main__.py` sits at 0.0% branch coverage** — the only module with no
  coverage at all. Small, but it is the entry point.
- **`lineage/projection_handlers.py` at 69.8%** is now the least-covered module
  after the split, below `legacy_bootstrap.py`. The split did not lose coverage
  (missed statements are identical); it revealed where the gap already was.
- **The `append_event` / `append_lifecycle_event` provenance asymmetry is more
  visible, not less.** Both names now sit in `model.py`'s `__all__` two lines
  apart — the half-guarded public one beside the fully-guarded one. IMPL-11
  forbade touching that boundary, so it was reported, not changed.

## CLAUDE.md Changes Made

- **Tech Stack** — the quality gate and MIT licensing/release tags added as
  first-class stack facts.
- **Environment & Setup** — the dev toolchain is opt-in and CI installs it per
  run; the four gate commands are named; the project is stated to be **quality
  tier 2**, with mutation absent by fact rather than by omission.
- **Project Structure** — `untrusted-content.md` and `version-display.md` added to
  the `references/` listing.
- **Key Conventions → Writing Skills** — the untrusted-content citation rule.
- **Current State** — the shared-references list extended to eleven.
- **Known Issues** — the 16 v4 cases annotated as `implemented`/`unverified` with
  their attempt and integration IDs, and explicitly **not** removed, because only
  an `impl-verify` event may close them.
- **Project Intelligence → Critical Paths** — 9 → 11 shared files.
- **Project Intelligence → Gotchas** — three new entries: the worktree
  `core.symlinks=false` observation extending the existing broken-symlink note;
  the snapshot deliberately not reading `.gitignore`; and line-number citations
  being ~75% stale before anyone moves code, with the two-grep sweep that catches
  the continuation form.
- **Versioning** — corrected "there is no CI and no git hook" (falsified by a
  sibling workstream in the same round) and replaced a self-staling tag count with
  the command that answers the question.

Also written by Workstream G in the same round and kept: `docs/pipeline-notes.md`
as CLAUDE.md's overflow target, and the byte-based cap in
`references/claude-md-template.md`.

## Deviations from plan

- **IMPL-11 created `lineage/schema.py`**, a module the card's Scope did not name.
  Forced by the card's own circular-import edge case. Classified must-do.
- **IMPL-15 fixed four empty `catch` blocks, not the one the source report
  claimed existed.** The DoD is phrased as an absence over `design-prototype/tools/`,
  so the other three are required by it rather than scope creep.
- **IMPL-2 ran lint unscoped** rather than over `lineage/` and `tests/` as the card
  said. The card's scope would have shipped a gate blind to
  `brain-memory/setup/retrieval-eval.py` (854 lines, six real findings).
- **IMPL-8 created 19 tags, not the DoD's 18.** The card's premise — that 1.19.0
  through 1.21.0 "live only in the uncommitted working tree" — was falsified by
  this run's own pre-round commit, which put `version.txt` at 1.21.0 on `main`
  durably. 1.19.0 and 1.20.0 joined the changelog-only category; 1.21.0 was tagged.
- **IMPL-13 extracted one `run_cli` helper** instead of three inline `with` blocks.
  Three occurrences is the workstream's own 3+ rule, and the same helper name and
  shape already exist independently in three other test modules.
- **IMPL-7 did not add the optional "group by consumer" taxonomy.** The file's
  existing `##` → `###` nesting already groups by consumer; a second cross-cutting
  taxonomy would risk misclassification for marginal gain.
- **IMPL-9 added no README badge.** The README contains no badges at all, so one
  would impose a style the file does not use. The card's fallback — a short
  License section near the end — was taken.
- **Orchestrator, outside any card:** corrected the new `## Versioning` section's
  "there is no CI and no git hook", which Workstream B falsified in the same round,
  and replaced its hard tag count with a command. Both are the documented
  pinned-sentence-versus-changed-behaviour collision, and the rule is that the code
  wins.

## Failed / skipped cards

None. All 16 cards were implemented.

## Verification beyond the suite

Because every card's own test scenario was `none` or `n/a` — this change set is
overwhelmingly markdown and configuration — the suite alone proves little about
what was actually required. Six hand mutation probes and four behavioural
demonstrations were run instead, and all ten discriminated:

| Probe / demonstration | Result |
|---|---|
| Untrusted-content citation coverage 16 → 15 | caught |
| Version-display citation variants 1 → 2 | caught |
| Contract heading `### Artifact finalization order` renamed | caught (`AssertionError`) |
| Contract heading `### Who runs this` renamed | caught (`IndexError` in `split`) |
| `projection.py`'s `MISSING_REF:case:` string altered | caught by the new captured-JSON assertion |
| Three ruff/mypy probes (unused import, type error, `zip` without `strict`) | each failed the gate; green on restore |
| Manifest path containing `$(…)` through `generate-fig.js` | **executed** before the fix, file-not-found after |
| Stub child that never exits, against `dump-frames.js` | base version still hung at 25 s; fixed version reported one FAIL and exited |
| 8-byte magic read on a 5 MiB non-matching donor | 5,242,880 bytes read before, 8 after; branch decisions identical on all four donor shapes |
| `sips` removed from `PATH` | one warning naming the platform requirement, valid `.fig`, stub thumbnail unchanged |

Two probes were *invalid on the first attempt and were redone*: an fd-leak check
that could never fail because `ulimit -n` here is 1,048,576, and an injection
fixture whose unbalanced quote made the old shell die on a parse error before the
substitution ran — which had looked like proof the old code was safe.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Process defect | medium | `lineage/snapshot.py` `DEFAULT_EXCLUSIONS` | Installing the quality gate made the repository generate `.coverage`, `.ruff_cache/` and `.mypy_cache/` inside the audited tree. The snapshot deliberately does not read `.gitignore`, so these enter the ref set and make the recorded code head depend on when someone last ran the linter. This run had to delete them by hand before every snapshot. | Do not simply add them to `DEFAULT_EXCLUSIONS` — that constant is an input to every ref set already on the ledger, so changing it makes historical refs unreproducible. Carry the exclusion set (or its digest) in the ref set or the registering event, then extend the defaults in the same change. |
| 2 | Tooling defect | medium | `lineage/cli.py` `append` subcommand | A successful `append` returns `{"event": {...}}` with no `appended` key, while a refusal returns `{"status", "reasons"}`. A caller checking a success flag reads a landed event as a failure — this run did exactly that, reported `WS-A APPEND FAILED`, and only discovered the event was on disk when the retry returned `STALE_GRAPH_HEAD` naming the event it had just written. | Return an explicit `"status": "appended"` alongside `event`, so success and refusal are told apart by the same field. |
| 3 | Harness defect | medium | `start-impl/SKILL.md` > `### The expected base in the agent briefing` | **Eight of eight** worktree agents across two rounds were created at the pre-round commit rather than the declared base, and all eight recovered only because the expected-base block told them to check. The skill compensates for the harness on every single launch; nothing fixes the harness. | Keep the block, and additionally have the orchestrator verify each worktree's `HEAD` at creation rather than relying on the agent to self-report. |
| 4 | Harness defect | medium | Claude Code `isolation: "worktree"` | Worktrees are created with `core.symlinks=false`, so all 17 `{skill}/references` symlinks materialize as 13-byte regular files while the index keeps mode 120000 and `git status` reports clean. Two agents reported it independently. A skill executing inside a worktree cannot resolve `references/*.md`, and IMPL-1's DoD item `[ -L {skill}/references ]` returns 17 false failures for a correct repository. | Set `core.symlinks=true` on worktree creation, and scope any symlink DoD check to the main tree explicitly. |
| 5 | Coverage gap | medium | `references/untrusted-content.md`, `references/version-display.md` | Both fixes span 16 and 17 sites and neither has an absence test, so a skill added later silently gets no untrusted-content citation and the version-display line can re-drift into a second variant. This repository's own documented guard for exactly this shape is an absence test across every file that could hold the pattern. | Add a test asserting that every `*/SKILL.md` except `kickstart` cites `references/untrusted-content.md`, and that the version-display citation hashes to one value across all 17. |
| 6 | Stale citation | medium | `references/lineage-v4.md`, `CLAUDE.md`, `docs/pipeline-notes.md`, `docs/tech-debt.md` | Of the 16 `model.py:NNN` / `cli.py:NNN` citations the projection split had to update, **12 were already wrong at the base commit** — one described as "inside `_apply_artifact`" was a dataclass comment, another pointed at `directory.mkdir`. Two arguments recorded in `CLAUDE.md` rested on them. Line-number citations decay faster than anyone renumbers them. | Cite the symbol, never the line. Add a test that fails on any `(model\|cli)\.py:[0-9]+` in a living document, and sweep for bare `` `:NNN` `` continuations too — that form sits on a different line from its anchor and survived the first sweep. |
| 7 | Process defect | medium | `impl-guide/SKILL.md`, guide head-note convention | The guide's head note stated all sixteen findings were "re-confirmed present at that new ref", yet three separate agents found stale inherited counts in their own cards — 33 vs 36 bullets, 9 vs 12 gotchas, 8 vs 9 issues, 13/~14 vs 12/16 headings. A re-confirmation that checks existence but not the numbers reads as a stronger warranty than it is. | Have the head note say exactly what was re-derived and what was carried, or re-derive every number a card states. A blanket "re-confirmed" makes an agent trust a figure the planner never checked. |
| 8 | Budget defect | low | `references/claude-md-template.md` | The new 40,000-byte CLAUDE.md cap left 94 bytes of headroom after a single round's mandatory post-implementation update, and this run had to trim its own additions twice to land under it. A cap that one documentation pass consumes entirely will force a curation pass every round, not once a quarter. | Either raise the cap with a stated per-round growth allowance, or state that the mandatory update may spill to `docs/pipeline-notes.md` by default rather than by exception. |
| 9 | Test-fixture gap | low | `design-prototype/tools/` | Running any of these tools end to end requires a donor `.fig` for its schema chunk, and none is checked in — the README says to extract one from a real Figma export. Verifying IMPL-3, IMPL-14 and IMPL-15 required synthesizing a valid `fig-kiwi` donor that exists only in a scratchpad. | Check in a minimal donor fixture, so the export pipeline can be exercised without a Figma account. |
| 10 | Budget conflict | low | `references/quality-feedback-loop.md` | Coverage instrumentation costs about 2.6× here (13.8 s → 35.9 s, and 44 s at the final ref), which puts a full-suite coverage run over the file's own `<30s` fast-tier budget. The guidance and the tool it prescribes disagree on this project. | State that the fast-tier budget applies to the scoped run and that a full-suite coverage pass belongs to the final check, or raise the budget with the measured figure. |
| 11 | Residual defect | low | `design-prototype/tools/dump-frames.js` | A frame killed at the timeout leaves a truncated `job.out` on disk. It is correctly counted as a failure now, but a later `generate-fig.js` run would consume the truncated file as if it were good. Deleting it was deliberately left out, because a re-run that times out would then destroy a previously good dump. | Write the dump to a temporary path and rename on success, so a partial file can never be mistaken for a complete one. |
| 12 | Scope defect | low | `docs/audits/code-review-report-v4.md` finding 2 | The card scoped lint to `lineage/` and `tests/`. `brain-memory/setup/retrieval-eval.py` (854 lines) is neither, and carried six real lint findings — a gate installed to the card's letter would have been blind to the largest unscoped file in the repository. | When a card names directories for a whole-project gate, derive the scope from what exists rather than from what the finding examined. |

## Suggested Memory Updates

**feedback — a stated convention that reproduces is worth checking, and this one did.**
All eight of the guide's published hypothesis and root-cause digests were
recomputed from the contract's own formula before being used, and all eight
matched exactly, including the `hyp_` derivation. The contract records that three
mutually incompatible digest conventions once existed here because of one extra
`canonical_json` call. Checking cost one script and closed that question for the
whole run — worth keeping as a reflex when a document publishes a digest a later
step must reproduce.

**feedback — the "inherited claim" anti-pattern is now measurable, not anecdotal.**
Across eight agents this run, five independently caught a stale figure in their
own card (heading counts, bullet counts, empty-catch count, tag premise, line
citations), and every one of them caught it *because the prompt told them to
re-derive rather than copy*. The two agents that ran probes without re-deriving
first produced an invalid probe each. This is the strongest evidence yet for the
existing `inherited_claims_must_be_rechecked` memory, and the actionable
refinement is that a *planner's* claim of re-confirmation is itself an inherited
claim.

## Follow-up
- Run `/impl-verify` — **no case is closed.** All 16 are `implemented` /
  `unverified`, and only a `verification_recorded` event can change that.
- Run `/redo-code-review` after verification: this was a large round (16 cards,
  eight attempts, a package restructure) and the delta against the v4 audit is
  the measurement that matters.
- The 12 findings above are process observations from executing this guide. They
  reach the graph only through a review that observes them — a `guide` and an
  `implementation_report` findings table can open cases via `ingest-findings`,
  which is why they are rows here rather than prose.
