# Implementation Report — Pointer Hygiene Repair

## Semantic retrieval

- **Semantic summary:** Repaired the post-cutover pointer surface end to end: consumer ingress staging, continued-flow lifecycle prose, finalization refs, terminal continuation, git/ingress seams, and classified residue guards; 894 tests, full Ruff and mypy gates, 80.4% global lineage branch coverage, and the terminal executable-quality ratchet pass on local `main`, not pushed or deployed.
- **Delivery state:** implemented — unverified.
- **Provenance:** guide `docs/impl-guides/pointer-hygiene-repair-art_pointer_hygiene_plan_20260801.md@git:6130083a0173754c30f28f4dc961b495a6f02f93`; changes `ec124f9`, `80319ab`, `bbedb33`, `74c9daa`, `60072e1`, `126709f`, `a5588b0`, `72d45fd`, `be2efa7`, `cbf093d`, `bc31a05`; verification `python3 -m unittest discover -s tests -t .` (894 passed), Ruff format/check, mypy, coverage, and terminal executable-quality ratchet.
- **Live/deployment boundary:** commits are locally integrated on `main`; not pushed, released, deployed, or live-verified.
- **Retrieval terms:** lean cutover; pointer hygiene; append lifecycle; git source identity; ingress staging; classified absence guard; terminal continuation; unverified implementation.

## Summary

- **Source guide:** `docs/impl-guides/pointer-hygiene-repair-art_pointer_hygiene_plan_20260801.md`
- **Source report:** `docs/audits/pointer-hygiene-review-art_pointer_hygiene_20260801.md`
- **Toolkit version:** 4.1.0 (not bumped; this invocation has no separate release approval)
- **Baseline tests:** 863
- **Final tests:** 894 (+31)
- **Branch coverage (changed code):** 80.4% global lineage branch coverage; terminal-continuation executable-quality ratchet passed (4 tests)
- **Mutation score:** N/A — this project has no mutation gate
- **Total cards:** 15 | ✅ 15 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** IMPL-2/3/4/12; IMPL-5/6; IMPL-7/8/9/10/11/14

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| IMPL-1 | Shared consumer staging contract | ✅ | Local ignore rule was not emitted by consumer recipes | shared mechanism | `references/lineage-v4.md`; `references/review-ingress.md`; `references/impl-guide-proposal.md`; `references/active-backlog-companion.md`; `references/impl-guide-active-backlog.md`; `kickstart/SKILL.md`; `learn-project/SKILL.md`; `tests/test_consumer_staging_contract.py` | 3 | Scratch consumer keeps `.review-lineage/pending/request.json` out of Git status. |
| IMPL-2 | Route `attempt_started` through `append` | ✅ | Deleted dispatch tool remained in live continued-flow prose | shared mechanism | `start-impl/SKILL.md`; `references/start-impl-routing.md`; `references/start-impl-dispatch.md`; `references/start-impl-local-ready-runner.md`; `references/start-impl-worker-brief.md`; `tests/test_start_impl_execution_contract.py`; `tests/test_start_impl_local_ready_runner_docs.py` | classified absence guard | 265 A-surface tests passed, including token reintroduction refusals. |
| IMPL-3 | Remove dead PREPARATION gates | ✅ | Documentation gated routes on unraisable legacy codes | shared mechanism | `extended-code-review/SKILL.md`; `product-review/SKILL.md`; `references/start-impl-routing.md`; `references/start-impl-finalization.md`; `tests/test_lineage_v4_code_product_contract.py`; `tests/test_lineage_v4_routing_contract.py` | updated anchored pins | Live reason codes and recovery pointers now match the lean root. |
| IMPL-4 | Rewrite snapshot-era finalization for git refs | ✅ | Finalization still prescribed deleted snapshot machinery | shared mechanism | `references/start-impl-finalization.md`; `tests/test_lineage_v4_routing_contract.py` | re-anchored absence/pin checks | Ref sets are clean-tree Git revisions and diffable directly. |
| IMPL-5 | Correct terminal `contract: 2` | ✅ | Accepted-facts prose drifted from executable contract | inline | `brain-memory/tools/terminal_continuation.py`; `references/terminal-continuation.md`; `tests/test_terminal_continuation_adoption.py` | terminal contract tests | The documented payload now validates as contract 2. |
| IMPL-6 | Allow registered skill names through `latest` filter | ✅ | Dynamic-reference filter rejected `latest-changes-review` | inline | `brain-memory/tools/terminal_continuation.py`; `tests/test_terminal_continuation_adoption.py` | 18-skill validation | Registered names remain valid while dynamic references stay refused. |
| IMPL-7 | Harden `_git` | ✅ | Git identity relied on ambient environment and weak subprocess handling | shared mechanism | `lineage/git_head.py`; `tests/test_lineage_v4_cli_flags.py` | foreign-`GIT_DIR`, timeout, encoding tests | Repository-selecting environment variables are stripped and reasons remain bounded. |
| IMPL-8 | Split `load_json` errors and guard closed pipe | ✅ | Host I/O and malformed JSON were conflated; output could escape status protocol | shared mechanism | `lineage/cli.py`; `tests/test_lineage_v4_cli_flags.py` | closed-pipe and host-I/O tests | CLI preserves its JSON status contract. |
| IMPL-9 | Check promised ref-set identity | ✅ | Source verification compared revisions but not repository identity | inline | `lineage/git_head.py`; `tests/test_lineage_v4_cli_flags.py` | identity mismatch tests | Fork/vendored identity cannot pass on a shared SHA alone. |
| IMPL-10 | Pin or privatize `verify_source_head` bypass | ✅ | Public bypass could weaken source verification without a constrained caller | inline | `lineage/ingress.py`; `lineage/model.py`; `lineage/projection.py`; `lineage/schema.py`; `tests/test_lineage_v4_validation.py` | boundary tests | The bypass is now constrained to its documented, tested ingress role. |
| IMPL-11 | Require ingress request keys | ✅ | Missing decision-bearing fields silently defaulted | shared mechanism | `lineage/cli.py`; `lineage/ingress.py`; `lineage/model.py`; `lineage/projection.py`; `lineage/schema.py`; `tests/test_lineage_v4_validation.py` | source-derived request inventory | Omitted fields are distinct from explicit empty values. |
| IMPL-12 | Re-anchor split/dedup citations | ✅ | Contract split left three live citations pointing at vanished headings | inline | `impl-guide/SKILL.md`; `references/start-impl-dispatch.md`; `references/start-impl-finalization.md`; `tests/test_lineage_v4_routing_contract.py` | reference-integrity coverage | All three point to their exact surviving headings. |
| IMPL-13 | Restore CLAUDE.md headroom | ✅ | Session context file exceeded its durable byte budget | shared mechanism | `CLAUDE.md`; `docs/pipeline-notes.md`; `references/skill-byte-budget.md` | 25 budget/document tests | Final `CLAUDE.md` is 37,893 bytes and retains >2 KB headroom. |
| IMPL-14 | Repair new-suite test defects | ✅ | Tests had stale fixture defaults and insufficiently scoped assertions | inline | `tests/test_lineage_lean_invariants.py`; `tests/test_lineage_v4_cli_flags.py`; `tests/test_lineage_v4_planner_contract.py`; `tests/test_lineage_v4_routing_contract.py`; `tests/test_lineage_v4_validation.py` | mutation checks | Fixtures state source availability explicitly and guards are non-vacuous. |
| IMPL-15 | Sweep deleted-symbol residue | ✅ | Lean-cutover deletions left active prose, archive inventory, and classifier residue | shared mechanism | `.gitignore`; `.review-lineage-archive/20260731-v4/cutover-receipt.json`; `docs/pipeline-notes.md`; `lineage/digests.py`; `lineage/git_head.py`; `lineage/linter.py`; `references/active-backlog-companion.md`; `references/impl-guide-active-backlog.md`; `references/lineage-v4-recovery.md`; `references/quality-feedback-loop.md`; `references/skill-byte-budget.md`; `references/start-impl-dispatch.md`; `references/start-impl-routing.md`; `references/start-impl-worker-brief.md`; `tests/test_lineage_lean_invariants.py`; `tests/test_lineage_v4_cli_flags.py`; `tests/test_lineage_v4_planner_contract.py`; `tests/test_lineage_v4_routing_contract.py` | 304 targeted tests; mutation reintroduced `resolve` | Classifier sweeps active live surfaces while preserving archive history. |

**Files changed by the round, claimed by no card:** none.

## Architectural changes

- `lineage/git_head.py` is the single hardened source-identity seam: it isolates Git invocation, binds repository identity, and emits bounded dirty-tree reasons.
- Ingress now treats omitted decision-bearing request fields as invalid rather than silently applying defaults.
- The residue sweep is classifier-based: it bans exact removed markers on live surfaces but does not turn ordinary English or `Path.resolve()` into a false positive.
- Consumer staging is now a shared contract emitted by bootstrap skills, rather than a repository-local ignore coincidence.

## Warnings

- The result is implementation evidence only. Every repaired source case remains `implemented`/`unverified` until `/impl-verify` records independent verification.

## CLAUDE.md Changes Made

- Curated the document to restore headroom and moved durable detail to `docs/pipeline-notes.md`.
- Added the lean-cutover convention: classify absence guards, preserve explicit empty-vs-omitted request semantics, and bound dirty-tree diagnostics.

## Deviations from plan

- G's mechanically restored worker scope brought back two active deleted-marker sites in `lineage/digests.py` and `references/lineage-v4-recovery.md`. The classifier immediately failed after merge; `cbf093d` is the minimal integration follow-up that removes those two markers again. The preserved recovery tag remains the worker's audit point; the final integrated result includes the necessary two-file correction.
- Final Ruff formatting adjusted only `tests/test_consumer_staging_contract.py`; the targeted consumer test and the full gate then passed.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | process defect | medium | `references/start-impl-dispatch.md` scope-recovery protocol | G's scope-recovery commit restored two live deleted-token sites and immediately failed the absence guard G introduced, so scope enforcement and classifier completeness contradicted one another. | Derive a residue workstream's ownership from its classifier target inventory, or allow a recorded post-merge reconciliation before scope recovery. |

## Continuation facts

- Guide artifact: `art_pointer_hygiene_plan_20260801`; source artifact: `art_pointer_hygiene_20260801`; all 15 guide cases were attempted.
- Pre-artifact graph frontier: `evt_pointer_hygiene_attempt_g_started_20260801` (`sha256:0386729a80c46f2331dc77414cdaeda11622938929be60a01aa6d56c2cafb708`).
- Result ref set: `repo_claude_skills` / `toolkit` / `git:bc31a0573656845076c29c911a6dedb4b27ed71f` / `git-tree:99a78626a4507718f79ef5459c51afc53989fd84` / `sha256:a7053574654b34c78b3c4c6b54dd6878b2437fdd039a91ab374c31dd2574b9a3`.
- Quality: 894 tests passed; Ruff format/check and mypy passed; global lineage coverage 80.4%; terminal executable-quality ratchet passed.
- Next authoritative step: `/impl-verify` against this report and the completed attempt events. Version remains 4.1.0 pending an explicit release decision.

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_pointer_hygiene_plan_20260801`; guide cases `case_be740bddd1aa22d2e14da3c8`, `case_f95d73e3656579193d1c752e`, `case_b797543a18c1985a4105ee30`, `case_cba7978abf061174092d8709`, `case_25298e9efb9c28e85a35eb16`, `case_caf0732b0bc13ac42e0e19bf`, `case_2e04973f42108dffdd4b860a`, `case_bb986c5d619d3928de5ea443`, `case_c5b98abe72e3b93b7d39c7fc`, `case_0663704944d883cbec846b11`, `case_7ef59704fb1b79563d3b53c3`, `case_137b9eddc46d4ba43fcddf4a`, `case_9d9fc78ade8e1e2db908bde2`, `case_3341278b3799dc1663e891a7`, `case_e12dcc08fe16ebc975933f78`; outstanding at byte finalization: none from the guide.
- **Ref sets:** R-review = `git:6130083a0173754c30f28f4dc961b495a6f02f93` / `git-tree:78a18d8090461e588968b777720bc5f3c3f671f6` / `sha256:3da67d5c4427e34e9b76db23d4e5ae47c825bd7edd13ef1dded3323678efe4cd`; R0 = `git:e07a0312a9a571d7422ea14efdc01756cea7c6ff` / `git-tree:6d90766c9befc7af2a32a229070332021a36ced9` / `sha256:fc8248cc9424843bdfad3fe18f8e2e2263786d62f258fa800228ea4c94d09f90`; R1 = `git:a5588b053959957c06d11c1bbe326e1c0f139ccf` / `git-tree:2c7625a9dfa3b2893723ff193286d640e5bc9363` / `sha256:fb412833bfdac2724f618360315c125f02bb4aadfcea86bd79fec2bd53a1da3c`; R2 = `git:bc31a0573656845076c29c911a6dedb4b27ed71f` / `git-tree:99a78626a4507718f79ef5459c51afc53989fd84` / `sha256:a7053574654b34c78b3c4c6b54dd6878b2437fdd039a91ab374c31dd2574b9a3`.
- **Graph frontier at byte finalization:** `evt_pointer_hygiene_attempt_g_started_20260801` / `sha256:0386729a80c46f2331dc77414cdaeda11622938929be60a01aa6d56c2cafb708`.
- **Attempts:**
  - **Attempt:** `attempt_ph_a_20260801`; cases IMPL-2/3/4/12; hypothesis `hyp_4818d42096f4e4c1` (`sha256:4818d42096f4e4c165e40e9c847a47db704cffa82a4cb0d007823771c1a4cce6`); root cause `sha256:fc7897a5b187fbb45561c0613bed6a42b28cfebe75827eae9cdad4cec0397c96`; base / expected R0; result R1; work state implemented; integration state cherry-picked; route change: none.
  - **Attempt:** `attempt_ph_b_20260801`; case IMPL-1; hypothesis `hyp_e869411ee2bcab37` (`sha256:e869411ee2bcab37824de56bdf3fcae3331fdef1810d2c7b7d3aba8c06050c18`); root cause `sha256:d75659af7bf436cfe4bd14ddab303f868ba7d0b4ccbea58ef40ac026a56139d4`; base / expected R0; result R1; work state implemented; integration state cherry-picked; route change: none.
  - **Attempt:** `attempt_ph_c_20260801`; cases IMPL-7/8/9/10/11/14; hypothesis `hyp_d2c420118c4b97ba` (`sha256:d2c420118c4b97ba2f8a774a9e1ef22e5d7be5828c87b8eeffc34c8c5540357c`); root cause `sha256:05a308af97e489b4de1bc07d8495016427a6193e225ca38a26f4584c121cee73`; base / expected R0; result R1; work state implemented; integration state cherry-picked; route change: none.
  - **Attempt:** `attempt_ph_d_20260801`; cases IMPL-5/6; hypothesis `hyp_c9dbd11c3779ec73` (`sha256:c9dbd11c3779ec7317fd949bfb48811ec2e3e2a7adbedfeb35e4785a604d1789`); root cause `sha256:e248a5a9d1fe42a5281e18f329db6ddf7456c56d727a76a6bcb272509902385a`; base / expected R0; result R1; work state implemented; integration state cherry-picked; route change: none.
  - **Attempt:** `attempt_ph_f_20260801`; case IMPL-13; hypothesis `hyp_cb2d0b225a22a4b8` (`sha256:cb2d0b225a22a4b84ab88db1a0d9ac7763a8bea02f8cd91d21182136ea13f513`); root cause `sha256:2bb11f0dcf05cce37fbdc201cceb8701887e9c642da9b9f9a7c99db7cda8f092`; base / expected R0; result R1; work state implemented; integration state cherry-picked; route change: none.
  - **Attempt:** `attempt_ph_g_20260801`; case IMPL-15; hypothesis `hyp_ec112a612774d3b5` (`sha256:ec112a612774d3b54ea0b0399e830051a034f983be112c2e57334e206c9d9869`); root cause `sha256:b71230b322a6a34017220c05d17fadf395a2a406292f1e68650199e883cc36a4`; base / expected R1; result R2; execution is implemented and its progress/integration events are appended after this report is bound; route change: none.
- **Integrations:**
  - **Integration:** `evt_pointer_hygiene_round1_integrated_20260801` (`sha256:65aac58424a8022517a7bb9ef45136a93da01f226a33a8c04a485c5c5f05a2c9`); operation `cherry_pick`; R0 → R1; attempts `attempt_ph_a_20260801`, `attempt_ph_b_20260801`, `attempt_ph_c_20260801`, `attempt_ph_d_20260801`, `attempt_ph_f_20260801`; their progress evidence digests are `sha256:52a079968a27903c50bcc6d452931f65d057f97cea0ced3e662157a3507a68ee`, `sha256:dc7d2905eb8dae45459a2f687b292195d66e3f2ec5416a8ac90c18763dc71c14`, `sha256:b16f2b65a01cf4368ded6bcba8ee34f737ff6f2675ad326d0372ebca15e67b60`, `sha256:70bdb95e1f1eb0180be490c10db1cf0cbccfd8bf682a9592b611721d34ed8f75`, `sha256:d300bf84b3c2dd83a0ff2f138b8aa55014c7d1ef129b0b89dd2ab1b68c2e62e7`.
  - **Integration:** Round 2 is deliberately appended after artifact registration; operation `cherry_pick`; R1 → R2; attempt `attempt_ph_g_20260801`; case IMPL-15.
- **Movement records:** `evt_pointer_hygiene_code_moved_20260801` (`sha256:a2a40398fa6be00e5a3fa0b81f174738e82469d6a55399f47bb54d0355c18eea`), operation `manual_hotfix`, R-review → R0, no attempt or case IDs; it records the clean guide/ingress commit advance without attributing a repair.
- **Evidence/release boundary:** unverified; locally integrated but not pushed or deployed; no live claim.
