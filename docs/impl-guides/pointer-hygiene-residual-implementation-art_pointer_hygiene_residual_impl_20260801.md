# Implementation Report — Pointer-hygiene residuals

- **Guide:** `art_pointer_hygiene_residual_plan_20260801`
- **Guide bytes digest:** `sha256:e528583f530d2d0498f1e0eb7242b238a95f8eca828243ef4e656bbec81a05dd`
- **Source artifact / bytes digest:** `art_pointer_hygiene_verify_20260801` / `sha256:209efae78524ffd269d72dc6290bc55f4d55bd2279efb58edd41b840e5eb0267`
- **Implementation run / artifact:** `run_pointer_hygiene_residual_impl_20260801` / `art_pointer_hygiene_residual_impl_20260801`
- **Date:** 2026-08-01
- **Toolkit version:** 4.1.0

## Lineage and routing

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`.
- **Guide admission:** the supplied guide bytes match the supplied digest, but
  its historical `git:f18a518362c033784c27f9b64274773225ea0734` document
  locator is unavailable in this checkout. The source report has the same
  locator problem. Neither was silently rewritten.
- **Bound guide:** a byte-identical rebound document,
  `art_pointer_hygiene_residual_rebound_20260801` at
  `git:f3b8bfe16b15be062b860d0afd7dfd180ed72eaf`, was admitted before any
  work. It retains the supplied guide and source byte digests while making the
  locally checkable document locator explicit.
- **Preflight:** the post-rebound case projection covered all fourteen guide
  cases. Routing, resolver, and strict graph lint passed before Round 1; lint
  was repeated on the current graph before this report.
- **Final implementation frontier before report settlement:**
  `evt_ph_residual_round4_recovery_integrated_20260801` at
  `git:5aec12d97624919adc744e068a0b55b4382b51a7`,
  `git-tree:5498f0dce33897ba247e9a61592d67f036cc7df6`,
  `sha256:a573eb5977c7cc1e66fe3348eb7f73373f59776d060e2b7067c831c9fdd6b75b`.
- **Closure boundary:** this is implementation evidence only. No
  `verification_recorded` event is emitted here and none of the fourteen cases
  is set to `verified_resolved`.

## Result

All fourteen cards were implemented in the guide's dependency order:

| Round | Workstream / cards | Protected result | Implementation result |
|---|---|---|---|
| 1 | B — IMPL-3, IMPL-9 | `e22f17d908aafed37fbbfa339c50229040da69e4` | Separate invocation-key validation from reference validation; validate skill identity against the runtime-discovered closed set. |
| 1 | A — IMPL-4, IMPL-8, IMPL-11 | `f74708a1d92d2636f3354c9e4ac4dcdec048dd29` | Typed `GitHeadError` statuses, one reachable `(repo_id, component)` seam, and complete repository-selector environment isolation. |
| 1 | D — IMPL-7, IMPL-12 | `11051b88d97170484f9938a3cc672919b1ee4b77` | Initial evidence and attribution implementation; its serial shared-worktree topology was later rejected as unfit for a formal handoff. |
| 2 | C — IMPL-2, IMPL-5 | `ff0e481e99aa86d745de8000e33e1f92e3697698` | Complete documented ingress required-key contracts and explicit `findings` omission refusal, including a truthful source-provenance correction. |
| 3 | E — IMPL-1, IMPL-6, IMPL-10, IMPL-13, IMPL-14 | `dea6cbb157ae8a75cd3a906a2502ea75f24fbe7b` | Live command/prose residue guards, level-aware citation validation, deleted bytecode removal, and restored pipeline exemplars. |
| recovery | D — IMPL-7, IMPL-12 | `5aec12d97624919adc744e068a0b55b4382b51a7` | Reject serial-base contamination before handoff and derive complete diff attribution with explicit approved-restoration partitioning. |

The recovery is a distinct attempt under the same rebound guide, after Round E
had integrated. It does not combine guides, reinterpret the earlier round as
accepted, or use a moving ref alias.

## Card completion and source evidence

| Card | Case | Delivered behavior | Exact implementation ref |
|---|---|---|---|
| IMPL-1 | `case_e8f390421d7c5e05c1e54646` | Replaced deleted merge-flow wording with the valid live artifact ingestion sequence; widened classified surfaces to skills and `CLAUDE.md`. | `dea6cbb…` |
| IMPL-2 | `case_69c773cd8bb6d6351d2fdbd5` | Published derived required-key contracts, including omitted-versus-empty semantics. | `ff0e481…` |
| IMPL-3 | `case_ee05551e943e0c1d95e12270` | Invocation identities no longer use reference-token filtering; reference fields remain strict. | `e22f17d…` |
| IMPL-4 | `case_49b303d82ab115f867de2cef` | Routed Git source failures by typed status instead of diagnostic substring. | `f74708a…` |
| IMPL-5 | `case_dcd7761e7a74e007475096ad` | Explicit-list findings ingress now refuses omitted `findings` while preserving the artifact-file route. | `ff0e481…` |
| IMPL-6 | `case_ef4193019fec2961d832741a` | Added parser-based file-and-level heading citation integrity checks and repaired live citations. | `dea6cbb…` |
| IMPL-7 | `case_96ddedb7d42498a68e4e1ce2` | Evidence records are keyed, fenced, non-empty, and gate-validated; recovery adds a serial-topology refusal before completion. | `5aec12d…` |
| IMPL-8 | `case_d0f939e8037fe7bf240b1a6a` | The live boundary enforces an exact repository/component pair once. | `f74708a…` |
| IMPL-9 | `case_6466eac23827538e56bdf9dd` | Every discovered skill is accepted and undiscovered literals are refused; discovery coverage is exact. | `e22f17d…` |
| IMPL-10 | `case_b682a5627519ddbfea070492` | Removed the exact dispatch bytecode remnant and verified no executable residue returns with redirected caches. | `dea6cbb…` |
| IMPL-11 | `case_9792b010749ff86e26ed3ca7` | Strips fixed and dynamic Git selector/config vectors while retaining non-selector host variables. | `f74708a…` |
| IMPL-12 | `case_6a0ad2525160fab2550c0bdb` | Uses NUL-safe protected-ref diffs for card attribution, including shared, unclaimed, and approved restoration files. | `5aec12d…` |
| IMPL-13 | `case_d5194825ca1446d3eea8d4b6` | Removed live deleted-symbol prose survivors and scans the full current classified surface. | `dea6cbb…` |
| IMPL-14 | `case_4b3f286b56b7e8bacf040b6a` | Restored the three relocated gotcha exemplars with stable live test/symbol pointers. | `dea6cbb…` |

### Diff-derived ownership

The workstream deltas are preserved by protected tags, not reconstructed from
card scope:

- B (`f3b8bfe… → e22f17d…`): terminal continuation module, terminal
  reference, and adoption/router tests.
- A (`e22f17d… → f74708a…`): `lineage/cli.py`,
  `lineage/git_head.py`, `lineage/ingress.py`, and Git hardening tests.
- C (`11051b8… → b253499… → ff0e481…`): `lineage/cli.py`, the three
  ingress references, and `tests/test_lineage_v4_cli_flags.py`. The
  correction only changes `references/lineage-v4-ingress.md` and that test.
- E (`ff0e481… → dea6cbb…`): 19 files across the live prose/citation
  surfaces and their guard tests.
- Recovery D (`dea6cbb… → 5aec12d…`): exactly the seven files shown in the
  accepted IMPL-12 record below.

The formal R1 protected-ref handoff matrix was deliberately **not accepted**:
B was built from `f3b8bfe…`, then A and D ran serially in the same checkout
while still declaring that common base. Thus their formal source ranges
contained preceding workers' changes. This report does not relabel those
foreign deltas as card work. Recovery D starts after the E integration,
detects exactly that serial-base shape, and fails it before any completion
claim. The protected refs retain the raw historical deltas for independent
inspection.

## Record-required evidence

The following are literal post-integration measurements. IMPL-10 and IMPL-13
were executed with redirected caches. IMPL-11 is a fresh equivalent two-repository
matrix; it is not represented as an impossible reconstruction of the historical
temporary fixtures. IMPL-12 is the byte-identical accepted protected-ref gate
output.

<!-- start-impl-record-evidence: IMPL-10/executable_remnant_scan -->
```text
command=PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/private/tmp/evidence-records-pycache python3 - <<'PY' (LeanCutoverResidueTests.executable_remnants over repository root after redirected-cache test)
scan_root=/Users/mkoslacz/Workspaces/claude/claude-skills
candidate_glob=*attempt_dispatch*
excluded_roots=.git,.review-lineage,.review-lineage-archive
candidate_count=0
classified_executable_remnants=()
classified_executable_remnant_count=0
exact_deleted_path=start-impl/tools/__pycache__/attempt_dispatch.cpython-312.pyc
exact_deleted_path_exists=False
```

<!-- start-impl-record-evidence: IMPL-11/git_identity_environment_vectors -->
```text
command=PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/private/tmp/evidence-records-pycache python3 - <<'PY' (fresh two-repository selector-injection matrix via lineage.git_head.current_git_ref_set)
fixture_source=repo_id=repo-source;component=toolkit;head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;tree=git-tree:829db7bf8bb9e598874484ed02ee85b2612ba526;content_digest=sha256:646f19a24778ac8df129c2c916403142f5b64f844e9854aa3e742fc248dc52e8
fixture_foreign=repo_id=repo-foreign;component=foreign;head=git:ca7b07e49486807d1d77894e59fbf0f18ff9ae35;tree=git-tree:fa613d0cb4298f0afcdb92e259a92c7a418e9ea5;content_digest=sha256:2fb514dc7e591b77e7ee03802c5932c98f03d654bdc814fa1a9e6a3a813944dd
vector_count=14
vector_01=baseline without selector injection;injected_selector_keys=-;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_02=GIT_DIR;injected_selector_keys=GIT_DIR;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_03=GIT_WORK_TREE;injected_selector_keys=GIT_WORK_TREE;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_04=GIT_INDEX_FILE;injected_selector_keys=GIT_INDEX_FILE;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_05=GIT_COMMON_DIR;injected_selector_keys=GIT_COMMON_DIR;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_06=GIT_NAMESPACE;injected_selector_keys=GIT_NAMESPACE;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_07=GIT_OBJECT_DIRECTORY;injected_selector_keys=GIT_OBJECT_DIRECTORY;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_08=GIT_ALTERNATE_OBJECT_DIRECTORIES;injected_selector_keys=GIT_ALTERNATE_OBJECT_DIRECTORIES;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_09=GIT_CEILING_DIRECTORIES;injected_selector_keys=GIT_CEILING_DIRECTORIES;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_10=GIT_DISCOVERY_ACROSS_FILESYSTEM;injected_selector_keys=GIT_DISCOVERY_ACROSS_FILESYSTEM;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_11=GIT_CONFIG_COUNT + sparse key/value;injected_selector_keys=GIT_CONFIG_COUNT,GIT_CONFIG_KEY_37,GIT_CONFIG_VALUE_37;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_12=GIT_CONFIG_PARAMETERS;injected_selector_keys=GIT_CONFIG_PARAMETERS;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_13=GIT_CONFIG_GLOBAL;injected_selector_keys=GIT_CONFIG_GLOBAL;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
vector_14=GIT_CONFIG_SYSTEM;injected_selector_keys=GIT_CONFIG_SYSTEM;resolved_repo_id=repo-source;resolved_component=toolkit;resolved_head=git:3e493827dab8575d52b04b802b6fee28ad5736fd;head_matches_source=True;tree_matches_source=True;content_digest_matches_source=True
```

<!-- start-impl-record-evidence: IMPL-12/attempt_file_attribution -->
```text
{
  "source_command": "git diff --no-ext-diff --name-only -z --no-renames dea6cbb157ae8a75cd3a906a2502ea75f24fbe7b 5aec12d97624919adc744e068a0b55b4382b51a7",
  "source_result": "7 NUL-delimited paths with a terminal NUL; this rendered matrix is the accepted protected-ref gate output, not card scope or worktree status.",
  "base_commit": "dea6cbb157ae8a75cd3a906a2502ea75f24fbe7b",
  "protected_ref": "refs/tags/impl-save/DR-5aec12d97624919adc744e068a0b55b4382b51a7",
  "protected_commit": "5aec12d97624919adc744e068a0b55b4382b51a7",
  "file_attribution": {
    "approved_restoration_files": [],
    "attempt_id": "attempt_ph_residual_evidence_recovery_20260801",
    "card_rows": [
      {
        "card_id": "IMPL-12",
        "files": [
          "references/start-impl-dispatch.md",
          "references/start-impl-finalization.md",
          "start-impl/SKILL.md",
          "start-impl/tools/execution_contract.py",
          "start-impl/tools/workstream_handoff.py",
          "tests/test_start_impl_handoff_contract.py"
        ]
      },
      {
        "card_id": "IMPL-7",
        "files": [
          "references/start-impl-dispatch.md",
          "references/start-impl-execution.md",
          "references/start-impl-finalization.md",
          "start-impl/SKILL.md",
          "start-impl/tools/execution_contract.py"
        ]
      }
    ],
    "changed_files": [
      "references/start-impl-dispatch.md",
      "references/start-impl-execution.md",
      "references/start-impl-finalization.md",
      "start-impl/SKILL.md",
      "start-impl/tools/execution_contract.py",
      "start-impl/tools/workstream_handoff.py",
      "tests/test_start_impl_handoff_contract.py"
    ],
    "excluded_graph_bookkeeping_files": [],
    "reconciliation": {
      "approved_restoration_files": [],
      "claimed_files": [
        "references/start-impl-dispatch.md",
        "references/start-impl-execution.md",
        "references/start-impl-finalization.md",
        "start-impl/SKILL.md",
        "start-impl/tools/execution_contract.py",
        "start-impl/tools/workstream_handoff.py",
        "tests/test_start_impl_handoff_contract.py"
      ],
      "report_files": [
        "references/start-impl-dispatch.md",
        "references/start-impl-execution.md",
        "references/start-impl-finalization.md",
        "start-impl/SKILL.md",
        "start-impl/tools/execution_contract.py",
        "start-impl/tools/workstream_handoff.py",
        "tests/test_start_impl_handoff_contract.py"
      ],
      "status": "complete",
      "unclaimed_files": []
    },
    "schema": "start-impl/attempt-file-attribution/v2",
    "shared_files": [
      {
        "card_ids": [
          "IMPL-12",
          "IMPL-7"
        ],
        "path": "references/start-impl-dispatch.md"
      },
      {
        "card_ids": [
          "IMPL-12",
          "IMPL-7"
        ],
        "path": "references/start-impl-finalization.md"
      },
      {
        "card_ids": [
          "IMPL-12",
          "IMPL-7"
        ],
        "path": "start-impl/SKILL.md"
      },
      {
        "card_ids": [
          "IMPL-12",
          "IMPL-7"
        ],
        "path": "start-impl/tools/execution_contract.py"
      }
    ],
    "unclaimed_files": []
  }
}
```

<!-- start-impl-record-evidence: IMPL-13/live_prose_scan -->
```text
command=PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/private/tmp/evidence-records-pycache python3 - <<'PY' (LeanCutoverResidueTests.live_prose_surfaces + classify for every current live surface)
scan_root=/Users/mkoslacz/Workspaces/claude/claude-skills
excluded_inputs=tests,docs/history,.review-lineage-archive
newly_included_surface_classes=skills,CLAUDE.md
surface_count=84
surface=lineage/__init__.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/__main__.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/active_planning.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/cli.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/digests.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/findings_table.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/git_head.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/ingress.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/linter.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/locator.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/model.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/projection.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/projection_handlers.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/schema.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/settlement.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=lineage/storage.py;class=lineage-docstrings-comments;classified_deleted_symbol_hits=()
surface=references/active-backlog-companion.md;class=reference;classified_deleted_symbol_hits=()
surface=references/baseline-allowlist.md;class=reference;classified_deleted_symbol_hits=()
surface=references/claude-md-template.md;class=reference;classified_deleted_symbol_hits=()
surface=references/conversion-review-areas-01-05.md;class=reference;classified_deleted_symbol_hits=()
surface=references/conversion-review-areas-06-09.md;class=reference;classified_deleted_symbol_hits=()
surface=references/conversion-review-areas-10-16.md;class=reference;classified_deleted_symbol_hits=()
surface=references/conversion-review-areas-17-23.md;class=reference;classified_deleted_symbol_hits=()
surface=references/conversion-review-areas-24-28.md;class=reference;classified_deleted_symbol_hits=()
surface=references/conversion-review-modes.md;class=reference;classified_deleted_symbol_hits=()
surface=references/documentation-integrity.md;class=reference;classified_deleted_symbol_hits=()
surface=references/goal-loop.md;class=reference;classified_deleted_symbol_hits=()
surface=references/impl-guide-active-backlog.md;class=reference;classified_deleted_symbol_hits=()
surface=references/impl-guide-proposal.md;class=reference;classified_deleted_symbol_hits=()
surface=references/legal-review-areas-01-03.md;class=reference;classified_deleted_symbol_hits=()
surface=references/legal-review-areas-04-09.md;class=reference;classified_deleted_symbol_hits=()
surface=references/legal-review-areas-10-13.md;class=reference;classified_deleted_symbol_hits=()
surface=references/legal-review-areas-14-17.md;class=reference;classified_deleted_symbol_hits=()
surface=references/legal-review-areas-18-21.md;class=reference;classified_deleted_symbol_hits=()
surface=references/legal-review-areas-22-24.md;class=reference;classified_deleted_symbol_hits=()
surface=references/lineage-v4-artifacts.md;class=reference;classified_deleted_symbol_hits=()
surface=references/lineage-v4-ingress.md;class=reference;classified_deleted_symbol_hits=()
surface=references/lineage-v4-recovery.md;class=reference;classified_deleted_symbol_hits=()
surface=references/lineage-v4.md;class=reference;classified_deleted_symbol_hits=()
surface=references/memory-schema.md;class=reference;classified_deleted_symbol_hits=()
surface=references/polish-output-profile.md;class=reference;classified_deleted_symbol_hits=()
surface=references/post-report-apply.md;class=reference;classified_deleted_symbol_hits=()
surface=references/quality-feedback-loop.md;class=reference;classified_deleted_symbol_hits=()
surface=references/quality-gate-receipt.md;class=reference;classified_deleted_symbol_hits=()
surface=references/repo-language-policy.md;class=reference;classified_deleted_symbol_hits=()
surface=references/review-areas.md;class=reference;classified_deleted_symbol_hits=()
surface=references/review-ingress.md;class=reference;classified_deleted_symbol_hits=()
surface=references/skill-byte-budget.md;class=reference;classified_deleted_symbol_hits=()
surface=references/start-impl-dispatch.md;class=reference;classified_deleted_symbol_hits=()
surface=references/start-impl-execution.md;class=reference;classified_deleted_symbol_hits=()
surface=references/start-impl-finalization.md;class=reference;classified_deleted_symbol_hits=()
surface=references/start-impl-local-ready-runner.md;class=reference;classified_deleted_symbol_hits=()
surface=references/start-impl-local-terminal-adapter.md;class=reference;classified_deleted_symbol_hits=()
surface=references/start-impl-round-manifest.md;class=reference;classified_deleted_symbol_hits=()
surface=references/start-impl-routing.md;class=reference;classified_deleted_symbol_hits=()
surface=references/start-impl-worker-brief.md;class=reference;classified_deleted_symbol_hits=()
surface=references/suggested-updates-template.md;class=reference;classified_deleted_symbol_hits=()
surface=references/terminal-continuation.md;class=reference;classified_deleted_symbol_hits=()
surface=references/untrusted-content.md;class=reference;classified_deleted_symbol_hits=()
surface=references/ux-review-areas-01-04.md;class=reference;classified_deleted_symbol_hits=()
surface=references/ux-review-areas-05-09.md;class=reference;classified_deleted_symbol_hits=()
surface=references/ux-review-areas-10-13.md;class=reference;classified_deleted_symbol_hits=()
surface=references/ux-review-areas-14-18.md;class=reference;classified_deleted_symbol_hits=()
surface=references/version-display.md;class=reference;classified_deleted_symbol_hits=()
surface=brain-memory/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=conversion-review/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=design-prototype/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=extended-code-review/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=impl-guide/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=impl-verify/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=kickstart/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=latest-changes-review/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=learn-project/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=legal-review/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=merge-reviews/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=open-threads/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=product-review/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=redo-code-review/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=session-wrap-up/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=start-impl/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=ux-review/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=vault-review/SKILL.md;class=skill;classified_deleted_symbol_hits=()
surface=CLAUDE.md;class=claude;classified_deleted_symbol_hits=()
surface=.gitignore;class=ignore;classified_deleted_symbol_hits=()
surface_class_counts=claude:1,ignore:1,lineage-docstrings-comments:16,reference:48,skill:18
total_deleted_symbol_hits=0
```

## Quality evidence

All caches and coverage data were held outside the repository in
`/private/tmp/global-validation-20260801.a9pUff`.

```text
Python full suite: 952 passed in 78.419 s
Ruff format --check: 407 files, passed
Ruff check: passed
mypy: 17 source files, passed
Branch coverage: 78.1% total (5,263 statements; configured threshold 73%)
Node suite: 69/69 passed
Node format and lint: passed
ShellCheck (tracked *.sh, severity=error): passed
./install.sh: passed; 36 owned symlinks refreshed
Recovery D targeted suite: 272 passed in 7.158 s
```

The E-specific audit was clear: 46 focused E tests plus 124 validation,
artifact, and start-impl tests passed; citation validation resolved 81
citations across 66 documents with zero failures. The A, B, C, and D targeted
suites, Ruff, mypy, and `git diff --check` passed in their protected-ref
measurements.

## Deviations and controlled recovery

1. The two supplied historical document locators were unavailable. The
   byte-identical rebound is an explicit new graph artifact, not a mutation of
   the original guide or source provenance.
2. The immutable Round C manifest omitted `lineage/cli.py` although IMPL-5
   explicitly scopes it. The implementation followed the card's explicit
   scope, then recorded the manifest discrepancy.
3. The guide's prose named a bare `register-artifact` merge sequence and a
   stale literal source count. The live implementation uses
   `ingest-merged-review --artifact-file` followed by lint, and derives the
   count from the current inventory. Those are correctness-preserving
   deviations.
4. Round 1's serial shared-worktree execution made the initial formal B/A/D
   handoff ranges unsuitable. Recovery D neither erases nor treats that range
   as proof; it adds the fail-closed `repository.diff:
   serial_base_contamination` control and produces the accepted recovery
   attribution record above.
5. The initial recovery brief was reissued as v3 after audit to include
   `execution_contract.py`. Its canonical digest is
   `sha256:f2a774dc03172e780f543a73d4d80d4d215ff8c33105e3caf4d5b2767d680e7f`.

## Handoff to independent `/impl-verify`

Run two independent verifications; neither may infer closure from this report.

1. **Lineage self-movement.** Verify
   `art_lineage_self_movement_impl_20260801` against the settled implementation
   ref `git:02a40137c9c73899ae3b46cfffa8ddfa3eeedf5b` and the independent audit
   `art_lineage_self_movement_audit_20260801`. Re-run strict graph lint,
   sidecar/status and exact document-byte checks, two-session no-self-movement,
   external-movement refusal, clone/CAS/worktree controls, and the global
   quality tier. Do not cite `f18a518 → 4228be6` as repair proof.
2. **Pointer-hygiene residuals.** Verify this artifact against
   `git:5aec12d97624919adc744e068a0b55b4382b51a7` and protected tags B, A,
   C, E, and DR listed above. Re-run all 14 card DoDs, fresh routing/resolver/
   lint, the exact rebinding and source-digest checks, all four record blocks,
   formal-handoff serial-contamination refusal, NUL-safe attribution, and the
   full global quality tier.

Only the separate verifier may emit `verification_recorded` or decide whether
any case is `verified_resolved`.
