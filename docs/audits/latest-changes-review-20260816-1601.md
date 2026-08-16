# Latest Changes Review — managed-probe host boundary and execution-plan recheck

**Toolkit version:** 8.1.1

**Scope:** current unstaged working-tree changes against `4b446a4f5b4cfde3659894067f4c9e663336f371` (`docs: plan latest changes remediation cycle`)

**Diff size:** 26 files changed, +8,607/-590 lines at review start

**Areas reviewed:** 1, 4, 5, 7, 9, 10, 11, 15–18

## Findings

| ID | Severity | File:Line | Problem | Fix |
|----|----------|-----------|---------|-----|
| LCR-01 | ❌ crit. | `references/scratch_workspace.py:137` | Host-side managed-probe Git commands suppress hooks and attributes but leave repository-configured `core.fsmonitor` active. A configured fsmonitor marker executed during host `worktree add`, `reset --hard`, and `clean`, outside the managed probe sandbox. | Centralize a sanitized host-Git environment, force `core.fsmonitor=false` on every host Git invocation, and add a marker regression proving no host execution. |
| LCR-02 | ❌ crit. | `references/scratch_workspace.py:513`, `:542` | `_run_git()` and `_run_git_input()` inherit caller `GIT_DIR` and related Git-routing/configuration variables. A caller can point the environment at repository B while naming repository A, and the probe accepts B-only refs while reporting A as source. | Remove routing/configuration overrides from every Git subprocess environment and add a cross-repository rejection regression. |
| LCR-03 | ⚠️ med. | `references/scratch_workspace.py:600`, `:948`, `:2638` | Cleanup of one repository's managed-probe digest root removes the common temporary family directory. A concurrent admission for another repository can retain that removed ancestor and fail capacity measurement or allocation. | Keep the shared family ancestor stable (or revalidate a stable ancestor before use) and add a deterministic two-repository interleaving regression. |
| LCR-04 | ⚠️ med. | `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md:195` | The new guide assigns `AGENTS.md` and `CLAUDE.md` to a launched shared-directory agent even though the runtime reserves those control documents to the orchestrator. The declared workstream cannot obey both contracts. | Make the workstream explicitly orchestrator-owned/sequential (or otherwise legal), keep exact ownership, and pin the shared-mode constraint in the artifact contract. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/latest-changes-review-20260816-1601.md#LCR-01` | a repository-configured fsmonitor marker never executes during managed-probe host Git setup or cleanup | `python3 -m unittest tests.test_scratch_workspace_contract` | Direct marker probe executed on host; regression absent |
| `docs/audits/latest-changes-review-20260816-1601.md#LCR-02` | a `GIT_DIR`-redirected managed-probe request for a B-only commit is rejected for repository A | `python3 -m unittest tests.test_scratch_workspace_contract` | Direct cross-repository probe accepted B's ref while reporting A; regression absent |
| `docs/audits/latest-changes-review-20260816-1601.md#LCR-03` | cleanup of one repository cannot remove the shared managed-probe family ancestor needed by another admission | `python3 -m unittest tests.test_scratch_workspace_contract` | Deterministic interleaving removed the parent and made the peer admission report `estimate-unavailable`; regression absent |
| `docs/audits/latest-changes-review-20260816-1601.md#LCR-04` | every shared-directory launched agent owns no orchestrator-reserved control document | `python3 -m unittest tests.test_goal_loop_contract` | Workstream B listed `AGENTS.md` and `CLAUDE.md`; artifact check did not enforce the runtime reservation |

## Quality-gate evidence

- `python3 -m coverage run --branch -m unittest discover -s tests -t .`: 869 tests passed before this review's findings were recorded; that result does not exercise the adversarial host-Git or concurrent-ancestor paths.
- Fresh latest-changes review reproduced the fsmonitor execution, Git-routing redirection, and common-ancestor deletion paths directly.
- `git diff --check`, `finding_guard.py check --root . --base HEAD`, payload budget, Ruff, mypy, and shellcheck passed at review time; none validates these missing boundaries.

## Summary

The autonomous-cycle and runtime-profile work is green on its existing contracts, but the managed-probe host boundary remains unsafe: untrusted repository Git configuration and caller Git environment can escape the claimed repository/sandbox, and concurrent cleanup can remove another repository's capacity ancestor. The successor plan also needs to obey the shared-directory ownership rule before it is executable.

❌ **Needs fixes before commit** — 4 findings: 2 critical, 2 medium.

## Handoff

- Source: `unstaged working tree against 4b446a4f5b4cfde3659894067f4c9e663336f371`
- Scope: `LCR-01`, `LCR-02`, `LCR-03`, `LCR-04`
- State: `reviewed`
- Evidence: fresh independent latest-changes review; direct fsmonitor, Git-routing, and concurrent-cleanup probes
- Next: `/impl-guide docs/audits/latest-changes-review-20260816-1601.md`
